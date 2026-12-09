-- Keep Hyprshell's Alt+Tab bindings, but switch focus directly between apps.
-- Toshy maps Command+Tab to these bindings; Command+grave has its own cycle.
local function app_id(window)
    if not window then return "" end
    local class = tostring(window.class or window.initialClass or ""):lower()
    return class == "org.codeberg.dnkl.foot.desktop" and "foot" or class
end

local app_history = {}
local window_history = {}

local function remember_app(id)
    if id == "" then return end
    for index = #app_history, 1, -1 do
        if app_history[index] == id then
            table.remove(app_history, index)
        end
    end
    table.insert(app_history, 1, id)
end

local function remember_window(window)
    if not window then return end
    local address = tostring(window.address)
    for index = #window_history, 1, -1 do
        if window_history[index] == address then
            table.remove(window_history, index)
        end
    end
    table.insert(window_history, 1, address)
    remember_app(app_id(window))
end

local function collect_apps()
    local apps = {}
    local available_by_id = {}
    local available_by_address = {}
    local discovered_apps = {}
    for _, window in ipairs(hl.get_windows({ mapped = true })) do
        local id = app_id(window)
        if id ~= "" then
            local address = tostring(window.address)
            available_by_id[id] = available_by_id[id] or window
            available_by_address[address] = window
            if not apps[id] then
                apps[id] = {}
                discovered_apps[#discovered_apps + 1] = id
            end
        end
    end

    for _, address in ipairs(window_history) do
        local window = available_by_address[address]
        if window then
            local id = app_id(window)
            if apps[id] and not apps[id].address then
                apps[id].address = address
            end
        end
    end
    for _, id in ipairs(discovered_apps) do
        if not apps[id].address then
            apps[id].address = tostring(available_by_id[id].address)
        end
    end

    local ordered = {}
    local seen = {}
    local function add_app(id)
        if apps[id] and not seen[id] then
            ordered[#ordered + 1] = { id = id, address = apps[id].address }
            seen[id] = true
        end
    end

    remember_window(hl.get_active_window())
    for _, id in ipairs(app_history) do add_app(id) end
    for _, id in ipairs(discovered_apps) do add_app(id) end
    return ordered, available_by_id, available_by_address
end

-- window.active includes every focus change, so the app order stays current
-- in memory without a popup process or a nested hyprctl call.
hl.on("window.active", function(window)
    remember_window(window)
end)

remember_window(hl.get_active_window())
for _, window in ipairs(hl.get_windows({ mapped = true })) do
    local id = app_id(window)
    local already_seen = false
    for _, known_id in ipairs(app_history) do
        if known_id == id then already_seen = true break end
    end
    if id ~= "" and not already_seen then
        app_history[#app_history + 1] = id
    end
end

local cycle_order
local cycle_index

local function reset_cycle()
    cycle_order = nil
    cycle_index = nil
end

local function cycle_apps(step)
    step = step < 0 and -1 or 1
    local available
    local available_by_address

    if not cycle_order then
        local current_apps
        cycle_order, current_apps, available_by_address = collect_apps()
        if #cycle_order < 2 then
            reset_cycle()
            return
        end

        local active_id = app_id(hl.get_active_window())
        local active_index = 0
        for index, app in ipairs(cycle_order) do
            if app.id == active_id then
                active_index = index
                break
            end
        end

        if active_index == 0 then
            -- On an empty workspace, start with the most recently used app.
            cycle_index = step > 0 and 1 or #cycle_order
        else
            cycle_index = (active_index - 1 + step) % #cycle_order + 1
        end
        available = current_apps
    else
        local _, current_apps, current_addresses = collect_apps()
        available = current_apps
        available_by_address = current_addresses
        cycle_index = (cycle_index - 1 + step) % #cycle_order + 1
    end

    -- If an app closes while Command is held, skip it and keep cycling.
    for _ = 1, #cycle_order do
        local app = cycle_order[cycle_index]
        local window = available_by_address[app.address] or available[app.id]
        if window then
            hl.dispatch(hl.dsp.focus({ window = window }))
            return
        end
        cycle_index = (cycle_index - 1 + step) % #cycle_order + 1
    end

    reset_cycle()
end

-- These hooks are also useful for checking the navigation in a live session.
hl._app_switcher_cycle = cycle_apps
hl._app_switcher_reset = reset_cycle

-- Replace only Hyprshell's Tab actions. Keep its non-Tab switch bindings,
-- including Alt+grave, intact.
local original_bind = hl._hyprshell_original_bind or hl.bind
hl._hyprshell_original_bind = original_bind
hl.bind = function(chord, action, options)
    local description = options and options.description or ""
    if description:match("^hyprshell%-keybind: Open Switch.*Tab$") then
        local reverse = description:find("(reverse)", 1, true) ~= nil
        action = function()
            cycle_apps(reverse and -1 or 1)
        end
    elseif description:match("^hyprshell%-keybind: Close Switch on ") then
        local original_action = action
        local tab_release = description == "hyprshell-keybind: Close Switch on Tab release if Alt is up"
        local modifier_release = description:find("Alt_l release", 1, true)
            or description:find("Alt_r release", 1, true)
        action = function()
            local switching_apps = cycle_order ~= nil
            if modifier_release then
                reset_cycle()
            elseif tab_release and not hl.is_key_down("Alt_L") and not hl.is_key_down("Alt_R") then
                reset_cycle()
            end

            -- Don't ask Hyprshell to animate/commit its Tab popup. Preserve its
            -- close behavior for other switch actions such as Alt+grave.
            if not switching_apps and original_action then
                hl.dispatch(original_action)
            end
        end
    end
    return original_bind(chord, action, options)
end

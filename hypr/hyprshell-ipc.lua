-- Hyprshell 4.10.10 starts a separate process for every switcher event. Those
-- processes can connect out of order during quick Alt+Tab taps. Send directly
-- from the compositor thread instead; Unix accepts connections in send order.
-- Keep Hyprshell responsible for registering/reloading its own binding set.
local unix = require("socket.unix")
local runtime = assert(os.getenv("XDG_RUNTIME_DIR"))
local instance = assert(os.getenv("HYPRLAND_INSTANCE_SIGNATURE"))
local socket_path = runtime .. "/hypr/" .. instance .. "/hyprshell.sock"

local function send(message)
    local client = assert(unix.stream())
    -- Bound any compositor stall if the daemon is unavailable or overloaded.
    client:settimeout(0.01)
    local ok, err = client:connect(socket_path)
    if ok then ok, err = client:send(message .. "\0") end
    client:close()
    if not ok then
        io.stderr:write("hyprshell IPC: ", tostring(err), "\n")
    end
end

-- This wraps registration, rather than racing the daemon with later unbinds.
-- Only the pinned switcher's six specifically identified bindings are changed.
local original_bind = hl._hyprshell_original_bind or hl.bind
hl._hyprshell_original_bind = original_bind
hl.bind = function(chord, action, options)
    local description = options and options.description or ""
    if description:match("^hyprshell%-keybind: Open Switch") then
        local reverse = description:find("(reverse)", 1, true) ~= nil
        action = function()
            send('{"OpenSwitch":{"reverse":' .. tostring(reverse) .. '}}')
        end
    elseif description:match("^hyprshell%-keybind: Close Switch on ") then
        local tab_release = description == "hyprshell-keybind: Close Switch on Tab release if Alt is up"
        action = function()
            -- Toshy releases its synthetic Tab on each tap while Alt stays held.
            if not tab_release or (not hl.is_key_down("Alt_L") and not hl.is_key_down("Alt_R")) then
                send('{"CloseSwitch":{"switch":true}}')
            end
        end
    end
    return original_bind(chord, action, options)
end

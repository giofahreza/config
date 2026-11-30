-- Hyprland 0.57+ Lua configuration. Toshy owns application shortcut translation.
local home = assert(os.getenv("HOME"))
dofile(home .. "/config/hypr/monitors.lua")
dofile(home .. "/config/hypr/hyprshell-ipc.lua")

for name, value in pairs({
    XCURSOR_THEME = "Adwaita", XCURSOR_SIZE = "24",
    HYPRCURSOR_THEME = "Adwaita", HYPRCURSOR_SIZE = "24",
    GTK_THEME = "Adwaita:dark", SHELL = "/bin/zsh",
}) do
    hl.env(name, value)
end

hl.config({
    general = {
        gaps_in = 0, gaps_out = 0, border_size = 1,
        col = {
            active_border = { colors = { "rgba(33ccffee)", "rgba(00ff99ee)" }, angle = 45 },
            inactive_border = "rgba(595959aa)",
        },
        resize_on_border = false, allow_tearing = false, layout = "dwindle",
    },
    decoration = {
        rounding = 0, rounding_power = 2,
        active_opacity = 1.0, inactive_opacity = 1.0,
        shadow = { enabled = true, range = 4, render_power = 3, color = 0xee1a1a1a },
        blur = { enabled = true, size = 3, passes = 1, vibrancy = 0.1696 },
    },
    animations = { enabled = true },
    dwindle = { preserve_split = true },
    master = { new_status = "master" },
    misc = {
        force_default_wallpaper = -1,
        disable_hyprland_logo = true,
        disable_splash_rendering = true,
    },
    input = {
        kb_layout = "us", kb_variant = "", kb_model = "", kb_options = "", kb_rules = "",
        follow_mouse = 1, sensitivity = 0,
        touchpad = { natural_scroll = true },
    },
})

for name, points in pairs({
    easeOutQuint = { { 0.23, 1 }, { 0.32, 1 } },
    easeInOutCubic = { { 0.65, 0.05 }, { 0.36, 1 } },
    linear = { { 0, 0 }, { 1, 1 } },
    almostLinear = { { 0.5, 0.5 }, { 0.75, 1 } },
    quick = { { 0.15, 0 }, { 0.1, 1 } },
}) do
    hl.curve(name, { type = "bezier", points = points })
end
for _, animation in ipairs({
    { "global", 10, "default" }, { "border", 5.39, "easeOutQuint" },
    { "windows", 4.79, "easeOutQuint" },
    { "windowsIn", 4.1, "easeOutQuint", "popin 87%" },
    { "windowsOut", 1.49, "linear", "popin 87%" },
    { "fadeIn", 1.73, "almostLinear" }, { "fadeOut", 1.46, "almostLinear" },
    { "fade", 3.03, "quick" }, { "layers", 3.81, "easeOutQuint" },
    { "layersIn", 4, "easeOutQuint", "fade" },
    { "layersOut", 1.5, "linear", "fade" },
    { "fadeLayersIn", 1.79, "almostLinear" }, { "fadeLayersOut", 1.39, "almostLinear" },
    { "workspaces", 1.94, "almostLinear", "fade" },
    { "workspacesIn", 1.21, "almostLinear", "fade" },
    { "workspacesOut", 1.94, "almostLinear", "fade" },
    { "zoomFactor", 7, "quick" },
}) do
    hl.animation({ leaf = animation[1], enabled = true, speed = animation[2],
        bezier = animation[3], style = animation[4] })
end

hl.gesture({ fingers = 3, direction = "horizontal", action = "workspace" })
hl.device({ name = "epic-mouse-v1", sensitivity = -0.5 })

hl.bind("SUPER + D", hl.dsp.exec_cmd("fuzzel --config " .. home .. "/config/fuzzel/fuzzel.ini"))
hl.bind("ALT + F4", hl.dsp.window.close())
hl.bind("ALT + F10", hl.dsp.window.fullscreen_state({ internal = 1, client = 0, action = "toggle" }))

-- Hyprshell owns Alt+Tab and all of its release bindings, including Alt+grave.
-- Command+grave uses a private Toshy backend so the two never overwrite each other.
local function cycle_app_window(step)
    local active = hl.get_active_window()
    if not active then return end
    local function app_class(window)
        local class = window.class:lower()
        return class == "org.codeberg.dnkl.foot.desktop" and "foot" or class
    end
    if app_class(active) == "" then return end
    local windows = {}
    for _, window in ipairs(hl.get_windows({ mapped = true })) do
        if app_class(window) == app_class(active) then
            windows[#windows + 1] = window
        end
    end
    if #windows < 2 then return end
    table.sort(windows, function(a, b) return a.address < b.address end)
    for index, window in ipairs(windows) do
        if window.address == active.address then
            hl.dispatch(hl.dsp.focus({ window = windows[(index - 1 + step) % #windows + 1] }))
            return
        end
    end
end
local backend = "SUPER + CTRL + ALT + "
hl.bind(backend .. "grave", function() cycle_app_window(1) end)
hl.bind("SHIFT + " .. backend .. "grave", function() cycle_app_window(-1) end)

hl.bind(backend .. "Left", hl.dsp.focus({ workspace = "e-1" }))
hl.bind(backend .. "Right", hl.dsp.focus({ workspace = "e+1" }))
hl.bind("SHIFT + " .. backend .. "Left", hl.dsp.window.move({ workspace = "e-1", follow = true }))
hl.bind("SHIFT + " .. backend .. "Right", hl.dsp.window.move({ workspace = "e+1", follow = true }))
for number = 1, 9 do
    hl.bind(backend .. number, hl.dsp.focus({ workspace = number }))
    hl.bind("SHIFT + " .. backend .. number, hl.dsp.window.move({ workspace = number, follow = true }))
end
hl.bind(backend .. "L", hl.dsp.exec_cmd("/usr/bin/swaylock -f -c 000000"))

-- Toshy's held Command is right Ctrl; preserve the existing drag behavior.
hl.bind("CTRL + mouse:272", hl.dsp.window.drag(), { mouse = true })
hl.bind("CTRL + mouse:273", hl.dsp.window.resize(), { mouse = true })

local screenshots = ' -o "$HOME/Documents/Screenshots"'
hl.bind("Print", hl.dsp.exec_cmd("hyprshot -m output" .. screenshots))
hl.bind("SHIFT + Print", hl.dsp.exec_cmd("hyprshot -m region" .. screenshots))
hl.bind("ALT + Print", hl.dsp.exec_cmd("hyprshot -m window" .. screenshots))
hl.bind("CTRL + Print", hl.dsp.exec_cmd("hyprshot -m output --clipboard-only"))
hl.bind("CTRL + SHIFT + Print", hl.dsp.exec_cmd("hyprshot -m region --clipboard-only"))
hl.bind("CTRL + ALT + Print", hl.dsp.exec_cmd("hyprshot -m window --clipboard-only"))
for key, command in pairs({
    XF86AudioRaiseVolume = "volume-up", XF86AudioLowerVolume = "volume-down",
    XF86AudioMute = "volume-mute-toggle", XF86AudioMicMute = "mic-mute-toggle",
    XF86MonBrightnessUp = "brightness-up", XF86MonBrightnessDown = "brightness-down",
}) do
    hl.bind(key, hl.dsp.exec_cmd(home .. "/.local/bin/" .. command), { locked = true, repeating = true })
end
for key, command in pairs({
    XF86AudioNext = "next", XF86AudioPause = "play-pause",
    XF86AudioPlay = "play-pause", XF86AudioPrev = "previous",
}) do
    hl.bind(key, hl.dsp.exec_cmd("playerctl " .. command), { locked = true })
end

hl.window_rule({ name = "suppress-maximize-events", match = { class = ".*" }, suppress_event = "maximize" })
hl.window_rule({
    name = "fix-xwayland-drags",
    match = { class = "^$", title = "^$", xwayland = true, float = true, fullscreen = false, pin = false },
    no_focus = true,
})
hl.window_rule({ name = "move-hyprland-run", match = { class = "hyprland-run" },
    move = "20 monitor_h-120", float = true })

hl.on("hyprland.start", function()
    hl.exec_cmd("mako")
    hl.exec_cmd("dbus-update-activation-environment --systemd GTK_THEME XDG_SESSION_TYPE XDG_CURRENT_DESKTOP WAYLAND_DISPLAY HYPRLAND_INSTANCE_SIGNATURE && "
        .. home .. "/.local/bin/toshy-services-restart")
    hl.exec_cmd(home .. "/.local/bin/toshy-tray")
    hl.exec_cmd(home .. "/.local/bin/start-hyprshell")
    hl.exec_cmd("systemctl --user restart hypr-waybar.service")
end)

-- T-448: memory of the compiled scripts alone, 64-bit PC Lua, with debug information as the autopilot loads them. No API, no variables: a lower bound.  texlua mem448.lua <script> ...
local keep, sum = {}, 0
for i, f in ipairs(arg) do collectgarbage(); collectgarbage(); local a = collectgarbage("count"); keep[i] = assert(loadfile(f)); collectgarbage(); collectgarbage(); local b = (collectgarbage("count") - a) * 1024; sum = sum + b; print(string.format("%-22s %6.0f bytes", f:match("[^/]+$"), b)) end
print(string.format("%-22s %6.0f bytes", "together", sum))

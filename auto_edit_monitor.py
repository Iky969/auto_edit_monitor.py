-- ==========================================
-- RAYFIELD UI: AUTO 5 MIN MONITOR (FIXED WEBHOOK)
-- ==========================================

local Rayfield = loadstring(game:HttpGet('https://sirius.menu/rayfield'))()
local Stats = game:GetService("Stats")
local Players = game:GetService("Players")
local HttpService = game:GetService("HttpService")

local localPlayer = Players.LocalPlayer
local startTime = os.time()
local webhookUrl = ""
local autoLoopEnabled = false

local Window = Rayfield:CreateWindow({
   Name = "Status & Backpack Monitor",
   LoadingTitle = "Loading Engine...",
   LoadingSubtitle = "Roblox Utility Tools",
   ConfigurationSaving = { Enabled = false }
})

local Tab = Window:CreateTab("Monitor", 4483362458)

-- Helper: Format Running Time
local function getRunningTime()
    local diff = os.time() - startTime
    local hours = math.floor(diff / 3600)
    local mins = math.floor((diff % 3600) / 60)
    local secs = diff % 60
    return string.format("%02dh %02dm %02ds", hours, mins, secs)
end

-- Helper: Hitung FPS & Ping
local function getPerformanceStats()
    local fps = math.floor(1 / Stats.Workspace.Heartbeat:GetRealtimeUpdateFrequency())
    local ping = math.floor(Stats.Network.ServerStatsItem["Data Ping"]:GetValue())
    return fps, ping
end

-- Universal HttpRequest Handler dengan Custom Headers
local function sendDiscordRequest(url, jsonBody)
    local requestFunc = request or http_request or (syn and syn.request) or (http and http.request) or (fluxus and fluxus.request)
    if not requestFunc then return nil, "Executor tidak mendukung HttpRequest" end

    local success, response = pcall(function()
        return requestFunc({
            Url = url,
            Method = "POST",
            Headers = {
                ["Content-Type"] = "application/json",
                ["User-Agent"] = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            },
            Body = jsonBody
        })
    end)

    if success then return response end
    return nil, tostring(response)
end

-- Fungsi Utama Kirim Webhook
local function sendStatusToWebhook()
    if webhookUrl == "" then
        Rayfield:Notify({Title = "Error", Content = "URL Webhook masih kosong!", Duration = 3})
        return
    end

    local fps, ping = getPerformanceStats()
    local runTime = getRunningTime()
    local backpackItems = {}

    -- Ambil Item di Backpack
    if localPlayer:FindFirstChild("Backpack") then
        for _, item in pairs(localPlayer.Backpack:GetChildren()) do
            table.insert(backpackItems, "• " .. tostring(item.Name))
        end
    end

    -- Ambil Item yang Sedang Dipegang
    if localPlayer.Character then
        for _, item in pairs(localPlayer.Character:GetChildren()) do
            if item:IsA("Tool") then
                table.insert(backpackItems, "• " .. tostring(item.Name) .. " (Equipped)")
            end
        end
    end

    local itemListText = #backpackItems > 0 and table.concat(backpackItems, "\n") or "Backpack Kosong"

    local payload = HttpService:JSONEncode({
        username = "Roblox Status Monitor",
        embeds = {{
            title = "📊 Performance & Backpack Status",
            color = 3447003,
            fields = {
                { name = "Player", value = tostring(localPlayer.Name), inline = true },
                { name = "FPS", value = tostring(fps) .. " FPS", inline = true },
                { name = "Ping", value = tostring(ping) .. " ms", inline = true },
                { name = "Running Time", value = tostring(runTime), inline = true },
                { name = "Backpack Items", value = tostring(itemListText), inline = false }
            },
            footer = { text = "Game ID: " .. tostring(game.PlaceId) }
        }}
    })

    local response, err = sendDiscordRequest(webhookUrl, payload)

    if response then
        if response.StatusCode == 204 or response.StatusCode == 200 then
            Rayfield:Notify({Title = "Success", Content = "Pesan terkirim ke Discord!", Duration = 3})
        else
            Rayfield:Notify({Title = "HTTP Error " .. tostring(response.StatusCode), Content = "Response: " .. tostring(response.Body), Duration = 5})
        end
    else
        Rayfield:Notify({Title = "Callback Error", Content = tostring(err), Duration = 5})
    end
end

-- Auto Loop Thread (5 Menit / 300 Detik)
task.spawn(function()
    while true do
        if autoLoopEnabled and webhookUrl ~= "" then
            sendStatusToWebhook()
            task.wait(300)
        else
            task.wait(1)
        end
    end
end)

-- ==========================================
-- UI ELEMENTS
-- ==========================================

Tab:CreateSection("Webhook Configuration")

Tab:CreateInput({
   Name = "Discord Webhook URL",
   PlaceholderText = "Paste Webhook URL di sini...",
   RemoveTextAfterFocusLost = false,
   Callback = function(Text)
      webhookUrl = Text
   end,
})

Tab:CreateToggle({
   Name = "Enable Auto Send (Every 5 Mins)",
   CurrentValue = false,
   Callback = function(Value)
      autoLoopEnabled = Value
      if Value then
          Rayfield:Notify({Title = "Auto Loop Active", Content = "Status akan terkirim setiap 5 menit.", Duration = 3})
      end
   end,
})

Tab:CreateButton({
   Name = "Send Manual Status Now",
   Callback = function()
      sendStatusToWebhook()
   end,
})

ini webhook discordnya hapus buat ui yang masukin link discord cukup yang setting berapa minimal @mods yang online untuk trigger kondisi offline 

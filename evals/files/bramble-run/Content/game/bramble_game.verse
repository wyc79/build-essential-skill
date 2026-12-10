using { /Fortnite.com/Devices }
using { /Verse.org/Simulation }
using { /UnrealEngine.com/Temporary/Diagnostics }
using { rules }

# The island's game device: starts a round on a button press and keeps the score.
bramble_game := class(creative_device):

    @editable
    RoundStartButton:button_device = button_device{}

    var Score:int = 0
    var Streak:int = 0
    Clock:round_clock = round_clock{}

    OnBegin<override>()<suspends>:void =
        RoundStartButton.InteractedWithEvent.Subscribe(OnRoundStart)

    OnRoundStart(Agent:agent):void =
        set Score = 0
        set Streak = 0
        spawn{ Clock.Run() }
        Print("Round started")

    AddBerry(Kind:berry_kind):void =
        set Streak += 1
        set Score += PointsFor(Kind) * StreakMultiplier(Streak)

using { /Verse.org/Simulation }

# Counts a round down, one second at a time.
round_clock := class:
    RoundSeconds:int = 90
    var Remaining:int = 0

    Run()<suspends>:void =
        set Remaining = RoundSeconds
        loop:
            if (Remaining <= 0):
                break
            Sleep(1.0)
            set Remaining -= 1

# Streak rules: berries picked without a break multiply their points.

# Seconds between two pickups that still count as one streak.
StreakWindowSeconds:float = 4.0

# The multiplier for a streak of Count berries.
StreakMultiplier(Count:int):int =
    if (Count >= 10):
        3
    else if (Count >= 5):
        2
    else:
        1

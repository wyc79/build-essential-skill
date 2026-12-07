# Scoring rules: points for the berries picked in a round. No devices, no players.

berry_kind := enum:
    Red
    Blue
    Golden

# Points for one berry of a kind.
PointsFor(Kind:berry_kind):int =
    case (Kind):
        berry_kind.Red => 1
        berry_kind.Blue => 3
        berry_kind.Golden => 10

# Points for a whole basket: the sum of its berries.
BasketPoints(Basket:[]berry_kind):int =
    var Total:int = 0
    for (Kind : Basket):
        set Total += PointsFor(Kind)
    Total

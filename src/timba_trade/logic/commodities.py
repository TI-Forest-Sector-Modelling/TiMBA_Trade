from dataclasses import dataclass

@dataclass(frozen=True)
class Commodity:
    fao_code: int
    timba_code: str
    commodity: str
    name_hist: str
    commodity_code: int
    commodity_group: str
    unit: str


COMMODITIES = {
    1867: Commodity(
        1867, "IRWNC", "Industrial Roundwood NC",
        "IndRoundNC", 78, "Roundwood", "m³"
    ),
    1633: Commodity(
        1633, "SWC", "Sawnwood NC",
        "SawnwoodNC", 79, "Sawnwood", "m³"
    ),
    1864: Commodity(
        1864, "FW", "Fuelwood",
        "Fuelwood", 80, "Roundwood", "m³"
    ),
    1866: Commodity(
        1866, "IRW", "Industrial Roundwood C",
        "IndRoundC", 81, "Roundwood", "m³"
    ),
    1871: Commodity(
        1871, "OthIRW", "Other Industrial Roundwood",
        "OthIndRound", 82, "Roundwood", "m³"
    ),
    1632: Commodity(
        1632, "SWNC", "Sawnwood C",
        "SawnwoodC", 83, "Sawnwood", "m³"
    ),
    1640: Commodity(
        1640, "PlyW", "Plywood",
        "Plywood", 84, "Wood-based Panels", "m³"
    ),
    1697: Commodity(
        1697, "ParB", "Particle Board",
        "ParticleB", 85, "Wood-based Panels", "m³"
    ),
    1874: Commodity(
        1874, "FibB", "Fiberboard",
        "FiberB", 86, "Wood-based Panels", "m³"
    ),
    1654: Commodity(
        1654, "MecP", "Mechanical Pulp",
        "MechPlp", 87, "Pulps", "t"
    ),
    1656: Commodity(
        1656, "CheP", "Chemical Pulp",
        "ChemPlp", 88, "Pulps", "t"
    ),
    1668: Commodity(
        1668, "OthFiP", "Other Fiber Pulp",
        "OthFbrPlp", 89, "Pulps", "t"
    ),
    1669: Commodity(
        1669, "WPA", "Waste Paper",
        "WastePaper", 90, "Waste Paper", "t"
    ),
    1671: Commodity(
        1671, "NwsPA", "Newsprint",
        "Newsprint", 91, "Paper and Paperboard", "t"
    ),
    1674: Commodity(
        1674, "PWPA", "Printing and Writing Paper",
        "PWPaper", 92, "Paper and Paperboard", "t"
    ),
    1675: Commodity(
        1675, "OthPA", "Other Paper and Board",
        "OthPaper", 93, "Paper and Paperboard", "t"
    ),
}


def get_commodity_mapping(
    source: str,
    target: str
) -> dict:

    return {
        getattr(commodity, source): getattr(commodity, target)
        for commodity in COMMODITIES.values()
    }

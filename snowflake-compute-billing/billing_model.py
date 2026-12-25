"""Expected credits for one warehouse wake-up: hourly rate x billed seconds, with a minimum."""
from dataclasses import dataclass


@dataclass(frozen=True)
class WarehouseType:
    credits_per_hour: float
    minimum_seconds: int

    def credits(self, seconds_running: float) -> float:
        if seconds_running <= 0:
            raise ValueError("seconds_running must be positive")
        return self.credits_per_hour * max(seconds_running, self.minimum_seconds) / 3600


# X-Small unless named otherwise. Gen2 rate is AWS and Google Cloud; Azure is 1.25.
GEN1 = WarehouseType(1.0, 60)
GEN2 = WarehouseType(1.35, 60)
SNOWPARK_XS = WarehouseType(1.0, 60)  # MEMORY_1X
SNOWPARK_M = WarehouseType(6.0, 60)  # Medium, MEMORY_16X (the default)
INTERACTIVE = WarehouseType(0.6, 3600)


def crossover_seconds(cheap_to_start: WarehouseType, cheap_to_run: WarehouseType) -> float:
    """Continuous uptime after which `cheap_to_run`'s minimum charge is the better deal."""
    floor = cheap_to_run.credits(1)
    return floor / cheap_to_start.credits_per_hour * 3600


if __name__ == "__main__":
    for name, wh in (("Gen1", GEN1), ("Gen2", GEN2), ("Snowpark XS", SNOWPARK_XS), ("Snowpark M", SNOWPARK_M), ("Interactive", INTERACTIVE)):
        print(f"{name:<12} {wh.credits(5):.6f} credits for one 5-second wake-up")
    print(f"Gen2 costs more than one Interactive hour after {crossover_seconds(GEN2, INTERACTIVE) / 60:.1f} minutes of uptime")

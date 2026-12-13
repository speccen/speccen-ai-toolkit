namespace HarbourEvents.Utilities;

public interface IClockUtility
{
    DateTimeOffset Now();
    DateOnly Today();
}

public class ClockUtility : IClockUtility
{
    public DateTimeOffset Now() => DateTimeOffset.UtcNow;

    public DateOnly Today() => DateOnly.FromDateTime(DateTime.UtcNow);
}

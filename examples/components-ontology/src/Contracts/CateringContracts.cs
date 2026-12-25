namespace HarbourEvents.Contracts;

/// <summary>A meal order for one event.</summary>
public record CateringOrder(long EventId, string Menu, int Persons);

/// <summary>Why the caterer did not accept a change.</summary>
public record CateringFault(string Code)
{
    public static readonly CateringFault MenuNotAvailable = new("menu-not-available");
}

/// <summary>A value, or the fault that says why there is none.</summary>
public record Outcome<T>(T? Value, CateringFault? Fault)
{
    public bool IsFault => Fault is not null;

    public static implicit operator Outcome<T>(CateringFault fault) => new(default, fault);
}

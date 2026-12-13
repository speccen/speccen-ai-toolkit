using HarbourEvents.Access;

namespace HarbourEvents.Engines;

public interface ISeatingEngine
{
    Task Assign(long bookingId);
}

// Not registered in Program.cs: the ontology resolves ISeatingEngine to its only implementer, as inferred.
public class SeatingEngine : ISeatingEngine
{
    private readonly IEventAccess _events;
    private readonly IBookingAccess _bookings;

    public SeatingEngine(IEventAccess events, IBookingAccess bookings)
    {
        _events = events;
        _bookings = bookings;
    }

    public async Task Assign(long bookingId)
    {
        var seats = await _events.FreeSeats(bookingId);
        await _bookings.AssignSeats(bookingId, seats);
    }
}

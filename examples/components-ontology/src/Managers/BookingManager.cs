using HarbourEvents.Access;
using HarbourEvents.Engines;

namespace HarbourEvents.Managers;

public interface IBookingManager
{
    Task<long> Book(long eventId, long personId, int quantity);
    Task Cancel(long bookingId);
    Task JoinWaitlist(long eventId, long personId);
}

/// <summary>Owns the booking operations: book, cancel, join the waitlist.</summary>
public class BookingManager : IBookingManager
{
    private readonly IPricingEngine _pricing;
    private readonly ISeatingEngine _seating;
    private readonly IBookingAccess _bookings;
    private readonly IEventAccess _events;
    private readonly IBillingManager _billing;

    public BookingManager(IPricingEngine pricing, ISeatingEngine seating, IBookingAccess bookings, IEventAccess events, IBillingManager billing)
    {
        _pricing = pricing;
        _seating = seating;
        _bookings = bookings;
        _events = events;
        _billing = billing;
    }

    public async Task<long> Book(long eventId, long personId, int quantity)
    {
        var ticketType = await _events.CheapestTicketType(eventId);
        var price = _pricing.Price(ticketType, quantity);
        var bookingId = await _bookings.Create(eventId, personId, ticketType, quantity, price);
        await _seating.Assign(bookingId);
        // A Manager calling another Manager: IDesign does not allow it; the ontology flags it.
        await _billing.Invoice(bookingId);
        return bookingId;
    }

    public Task Cancel(long bookingId) => _bookings.Cancel(bookingId);

    public Task JoinWaitlist(long eventId, long personId) => _bookings.AddToWaitlist(eventId, personId);
}

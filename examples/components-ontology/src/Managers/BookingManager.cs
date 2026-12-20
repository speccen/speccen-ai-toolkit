using HarbourEvents.Access;
using HarbourEvents.Contracts;
using HarbourEvents.Engines;

namespace HarbourEvents.Managers;

public interface IBookingManager
{
    Task<BookingDto> Book(BookRequest request);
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

    public async Task<BookingDto> Book(BookRequest request)
    {
        if (request.Quantity > 10) throw new ArgumentException("at most 10 seats per booking");
        var ticketType = await _events.CheapestTicketType(request.EventId);
        var price = _pricing.Price(ticketType, request.Quantity);
        var booking = await _bookings.Create(request, ticketType, price);
        try
        {
            await _seating.Assign(booking.Id);
        }
        catch (NoSeatsLeftException)
        {
            await _bookings.Cancel(booking.Id);
            throw;
        }
        if (price > 0)
        {
            // A Manager calling another Manager: IDesign does not allow it; the ontology flags it.
            await _billing.Invoice(booking.Id);
        }
        return booking;
    }

    public Task Cancel(long bookingId) => _bookings.Cancel(bookingId);

    public Task JoinWaitlist(long eventId, long personId) => _bookings.AddToWaitlist(eventId, personId);
}

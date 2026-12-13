using Fixture.Access;
using Fixture.Engines;

namespace Fixture.Managers;

public interface IBookingManager
{
    Task<int> Book(int eventId);
    Task Cancel(int bookingId);
}

/* A comment that mentions class Fake must not become a component. */
public class BookingManager : IBookingManager
{
    private readonly IPricingEngine _pricing;
    private readonly IVenueAccess _venues;
    private readonly IAuditEngine _audit;
    private readonly IPaymentAccess _payments;

    public BookingManager(IPricingEngine pricing, IVenueAccess venues, IAuditEngine audit, IPaymentAccess payments)
    {
        _pricing = pricing;
        _venues = venues;
        _audit = audit;
        _payments = payments;
    }

    public async Task<int> Book(int eventId)
    {
        var price = _pricing.Price(eventId);
        var venue = await _venues.Get(eventId);
        _audit.Record("class Ghost is only text");
        await _payments.Charge(price);
        return Validate(venue);
    }

    public Task Cancel(int bookingId)
    {
        return _venues.Release(bookingId);
    }

    private int Validate(object venue) => venue is null ? 0 : 1;
}

using HarbourEvents.Access;
using HarbourEvents.Contracts;
using HarbourEvents.Utilities;

namespace HarbourEvents.Engines;

public interface IInvoicingEngine
{
    Task<InvoiceDto> Compose(long bookingId);
}

public class InvoicingEngine : IInvoicingEngine
{
    private readonly IBookingAccess _bookings;
    private readonly IBillingAccess _billing;
    private readonly IClockUtility _clock;

    public InvoicingEngine(IBookingAccess bookings, IBillingAccess billing, IClockUtility clock)
    {
        _bookings = bookings;
        _billing = billing;
        _clock = clock;
    }

    public async Task<InvoiceDto> Compose(long bookingId)
    {
        var lines = await _bookings.Lines(bookingId);
        return await _billing.CreateInvoice(bookingId, lines, _clock.Today());
    }
}

using HarbourEvents.Contracts;
using HarbourEvents.Data;

namespace HarbourEvents.Access;

public interface IBookingAccess
{
    Task<BookingDto> Create(BookRequest request, object ticketType, decimal price);
    Task Cancel(long bookingId);
    Task AddToWaitlist(long eventId, long personId);
    Task AssignSeats(long bookingId, IReadOnlyList<long> seats);
    Task<IReadOnlyList<BookingLineDto>> Lines(long bookingId);
    Task<long> Holder(long bookingId);
    Task RecordCheckIn(long bookingId, long sessionId);
}

public class BookingAccess : IBookingAccess
{
    private readonly HarbourDbContext _db;

    public BookingAccess(HarbourDbContext db)
    {
        _db = db;
    }

    public async Task<BookingDto> Create(BookRequest request, object ticketType, decimal price)
    {
        var booking = new Booking { EventId = request.EventId, PersonId = request.PersonId };
        _db.Bookings.Add(booking);
        _db.BookingLines.Add(new BookingLine { Booking = booking, Quantity = request.Quantity, UnitPrice = price });
        await _db.SaveChangesAsync();
        return new BookingDto { Id = booking.Id, Reference = booking.Reference };
    }

    public async Task Cancel(long bookingId)
    {
        var booking = await _db.Bookings.FindAsync(bookingId);
        booking!.StatusCode = "cancelled"; // removes the booking
        await _db.SaveChangesAsync();
    }

    public async Task AddToWaitlist(long eventId, long personId)
    {
        _db.WaitlistEntries.Add(new WaitlistEntry { EventId = eventId, PersonId = personId });
        await _db.SaveChangesAsync();
    }

    public async Task AssignSeats(long bookingId, IReadOnlyList<long> seats)
    {
        foreach (var seat in seats)
        {
            _db.SeatAssignments.Add(new SeatAssignment { SeatId = seat });
        }
        await _db.SaveChangesAsync();
    }

    public async Task<IReadOnlyList<BookingLineDto>> Lines(long bookingId) =>
        await _db.BookingLines.Where(l => l.BookingId == bookingId)
            .Select(l => new BookingLineDto { Quantity = l.Quantity, UnitPrice = l.UnitPrice }).ToListAsync();

    public async Task<long> Holder(long bookingId) => (await _db.Bookings.FindAsync(bookingId))!.PersonId;

    public async Task RecordCheckIn(long bookingId, long sessionId)
    {
        _db.CheckIns.Add(new CheckIn { BookingId = bookingId, SessionId = sessionId });
        await _db.SaveChangesAsync();
    }
}

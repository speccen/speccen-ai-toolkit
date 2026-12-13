using HarbourEvents.Data;

namespace HarbourEvents.Access;

public interface IBookingAccess
{
    Task<long> Create(long eventId, long personId, object ticketType, int quantity, decimal price);
    Task Cancel(long bookingId);
    Task AddToWaitlist(long eventId, long personId);
    Task AssignSeats(long bookingId, IReadOnlyList<long> seats);
    Task<IReadOnlyList<object>> Lines(long bookingId);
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

    public async Task<long> Create(long eventId, long personId, object ticketType, int quantity, decimal price)
    {
        var booking = new Booking { EventId = eventId, PersonId = personId };
        _db.Bookings.Add(booking);
        _db.BookingLines.Add(new BookingLine { Booking = booking, Quantity = quantity, UnitPrice = price });
        await _db.SaveChangesAsync();
        return booking.Id;
    }

    public async Task Cancel(long bookingId)
    {
        var booking = await _db.Bookings.FindAsync(bookingId);
        booking!.StatusCode = "cancelled";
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

    public async Task<IReadOnlyList<object>> Lines(long bookingId) =>
        await _db.BookingLines.Where(l => l.BookingId == bookingId).ToListAsync<object>();

    public async Task<long> Holder(long bookingId) => (await _db.Bookings.FindAsync(bookingId))!.PersonId;

    public async Task RecordCheckIn(long bookingId, long sessionId)
    {
        _db.CheckIns.Add(new CheckIn { BookingId = bookingId, SessionId = sessionId });
        await _db.SaveChangesAsync();
    }
}

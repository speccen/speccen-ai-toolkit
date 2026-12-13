using Fixture.Data;

namespace Fixture.Access;

public interface IVenueAccess
{
    Task<Fixture.Contracts.VenueDto> Get(int id);
    Task Release(int bookingId);
}

public class VenueAccess : IVenueAccess
{
    private readonly AppDbContext _db;

    public VenueAccess(AppDbContext db)
    {
        _db = db;
    }

    public async Task<Fixture.Contracts.VenueDto> Get(int id)
    {
        var room = _db.Rooms.FirstOrDefault(r => r.VenueId == id);
        return await _db.Venues.FindAsync(id);
    }

    public async Task Release(int bookingId)
    {
        var booking = await _db.Bookings.FindAsync(bookingId);
        _db.Tickets.RemoveRange(_db.Tickets.Where(t => t.BookingId == bookingId));
        await _db.SaveChangesAsync();
    }
}

using HarbourEvents.Data;

namespace HarbourEvents.Access;

public interface IPersonAccess
{
    Task<object?> Find(long personId);
}

public class PersonAccess : IPersonAccess
{
    private readonly HarbourDbContext _db;

    public PersonAccess(HarbourDbContext db)
    {
        _db = db;
    }

    public async Task<object?> Find(long personId) => await _db.People.FindAsync(personId);
}

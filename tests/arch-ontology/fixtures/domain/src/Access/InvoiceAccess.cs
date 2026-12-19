using Domain.Data;

namespace Domain.Access;

public interface IInvoiceAccess
{
    Task SetStatus(long id, string status);
    Task Void(long id);
}

public class InvoiceAccess : IInvoiceAccess
{
    private readonly AppDbContext _db;

    public InvoiceAccess(AppDbContext db)
    {
        _db = db;
    }

    public async Task SetStatus(long id, string status)
    {
        var invoice = await _db.Invoices.FindAsync(id);
        invoice!.StatusCode = status;
        await _db.SaveChangesAsync();
    }

    public async Task Void(long id)
    {
        var invoice = await _db.Invoices.FindAsync(id);
        invoice!.StatusCode = "void";
        await _db.SaveChangesAsync();
    }
}

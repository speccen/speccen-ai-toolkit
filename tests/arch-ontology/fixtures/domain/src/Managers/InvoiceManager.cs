using Domain.Access;

namespace Domain.Managers;

public class InvoiceManager
{
    private readonly IInvoiceAccess _invoices;

    public InvoiceManager(IInvoiceAccess invoices)
    {
        _invoices = invoices;
    }

    public Task Issue(long id) => _invoices.SetStatus(id, "issued");

    public Task Void(long id) => _invoices.Void(id);
}

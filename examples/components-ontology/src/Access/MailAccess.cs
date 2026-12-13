using HarbourEvents.Contracts;

namespace HarbourEvents.Access;

public interface IMailAccess
{
    Task SendInvoice(InvoiceDto invoice);
}

// A typed HttpClient: its base address comes from configuration (Mail:BaseUrl), so the ontology records no host.
public class MailAccess : IMailAccess
{
    private readonly HttpClient _http;

    public MailAccess(HttpClient http)
    {
        _http = http;
    }

    public async Task SendInvoice(InvoiceDto invoice)
    {
        await _http.PostAsync($"messages/invoice/{invoice.Number}", null);
    }
}

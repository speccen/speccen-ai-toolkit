namespace HarbourEvents.Access;

public interface IMailAccess
{
    Task SendInvoice(long invoiceId);
}

// A typed HttpClient: its base address comes from configuration (Mail:BaseUrl), so the ontology records no host.
public class MailAccess : IMailAccess
{
    private readonly HttpClient _http;

    public MailAccess(HttpClient http)
    {
        _http = http;
    }

    public async Task SendInvoice(long invoiceId)
    {
        await _http.PostAsync($"messages/invoice/{invoiceId}", null);
    }
}

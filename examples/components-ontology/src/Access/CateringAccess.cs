using System.Net.Http.Json;
using HarbourEvents.Contracts;

namespace HarbourEvents.Access;

public interface ICateringAccess
{
    Task<Outcome<CateringOrder>> Find(long eventId);
    Task<Outcome<CateringOrder>> Save(CateringOrder order);
    Task<IReadOnlyList<string>> Menus();
}

/// <summary>Talks to the API of the caterer.</summary>
public class CateringAccess : ICateringAccess
{
    private readonly HttpClient _http;

    public CateringAccess(HttpClient http)
    {
        _http = http;
    }

    public async Task<Outcome<CateringOrder>> Find(long eventId)
    {
        var order = await _http.GetFromJsonAsync<CateringOrder>($"orders/{eventId}");
        return new Outcome<CateringOrder>(order, null);
    }

    public async Task<Outcome<CateringOrder>> Save(CateringOrder order)
    {
        var response = await _http.PostAsJsonAsync("orders", order);
        return response.IsSuccessStatusCode ? new Outcome<CateringOrder>(order, null) : new CateringFault("not-saved");
    }

    public async Task<IReadOnlyList<string>> Menus() =>
        await _http.GetFromJsonAsync<List<string>>("menus") ?? new List<string>();
}

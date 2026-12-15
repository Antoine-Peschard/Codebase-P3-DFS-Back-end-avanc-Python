using System.Net.Http.Json;
using EquipIT.Front.Models;

namespace EquipIT.Front.Services;

public class EquipmentApiService
{
    private readonly HttpClient _http;

    public EquipmentApiService(HttpClient http)
    {
        _http = http;
    }

    public async Task<List<Equipment>> GetEquipmentAsync()
    {
        return await _http.GetFromJsonAsync<List<Equipment>>("api/equipment/") ?? [];
    }

    public async Task BorrowAsync(int id, string firstName, string lastName)
    {
        var request = new BorrowRequest { FirstName = firstName, LastName = lastName };
        var response = await _http.PutAsJsonAsync($"api/equipment/{id}/borrow/", request);
        response.EnsureSuccessStatusCode();
    }

    public async Task ReturnAsync(int id)
    {
        var response = await _http.PutAsync($"api/equipment/{id}/return/", null);
        response.EnsureSuccessStatusCode();
    }

}
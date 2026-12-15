using System.Text.Json.Serialization;

namespace EquipIT.Front.Models;

public class BorrowRequest
{
    [JsonPropertyName("first_name")]
    public string FirstName { get; set; } = string.Empty;

    [JsonPropertyName("last_name")]
    public string LastName { get; set; } = string.Empty;
}
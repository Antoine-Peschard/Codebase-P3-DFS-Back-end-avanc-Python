using System.Text.Json.Serialization;

namespace EquipIT.Front.Models;

public class Equipment
{
    public int Id { get; set; }
    public string Name { get; set; } = string.Empty;
    public string Category { get; set; } = string.Empty;

    [JsonPropertyName("is_available")]
    public bool IsAvailable { get; set; }

    [JsonPropertyName("borrower_first_name")]
    public string? BorrowerFirstName { get; set; }

    [JsonPropertyName("borrower_last_name")]
    public string? BorrowerLastName { get; set; }

    [JsonPropertyName("borrowed_at")]
    public DateTime? BorrowDate { get; set; }

    [JsonPropertyName("returned_at")]
    public DateTime? LastReturnDate { get; set; }
}
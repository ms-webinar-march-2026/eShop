using Microsoft.AspNetCore.Components.Authorization;
using Microsoft.JSInterop;

namespace eShop.WebApp.Services;

public class FavoritesState(IJSRuntime js, AuthenticationStateProvider authenticationStateProvider)
{
    private HashSet<int> _favorites = [];
    private bool _loaded;

    public async Task<IReadOnlySet<int>> GetFavoritesAsync()
    {
        await EnsureLoadedAsync();
        return _favorites;
    }

    public async Task<bool> IsFavoriteAsync(int productId)
    {
        await EnsureLoadedAsync();
        return _favorites.Contains(productId);
    }

    /// <summary>
    /// Toggles the favorite state of a product.
    /// </summary>
    /// <returns>True if the product is now a favorite; false if it was removed.</returns>
    public async Task<bool> ToggleFavoriteAsync(int productId)
    {
        await EnsureLoadedAsync();

        if (_favorites.Contains(productId))
        {
            _favorites.Remove(productId);
        }
        else
        {
            _favorites.Add(productId);
        }

        await PersistAsync();
        return _favorites.Contains(productId);
    }

    private async Task EnsureLoadedAsync()
    {
        if (_loaded) return;

        var userId = await GetUserIdAsync();
        if (userId is null)
        {
            _loaded = true;
            return;
        }

        var ids = await js.InvokeAsync<int[]>("getFavorites", userId);
        _favorites = [.. ids];
        _loaded = true;
    }

    private async Task PersistAsync()
    {
        var userId = await GetUserIdAsync();
        if (userId is null) return;

        await js.InvokeVoidAsync("setFavorites", userId, _favorites.ToArray());
    }

    private async Task<string?> GetUserIdAsync()
    {
        var state = await authenticationStateProvider.GetAuthenticationStateAsync();
        var user = state.User;
        if (user.Identity?.IsAuthenticated != true) return null;

        return user.FindFirst("sub")?.Value
            ?? user.FindFirst(System.Security.Claims.ClaimTypes.NameIdentifier)?.Value;
    }
}

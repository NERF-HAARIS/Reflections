import { afterEach, describe, expect, it, vi } from "vitest";
import { ApiError, apiFetch } from "@/lib/api";
import { useAuthStore } from "@/store/auth";

describe("apiFetch", () => {
  afterEach(() => {
    vi.restoreAllMocks();
    useAuthStore.getState().clearSession();
  });

  it("attaches Authorization Bearer token when session exists", async () => {
    useAuthStore.getState().setSession("jwt-token-123", {
      id: "u1",
      email: "test@example.com",
      full_name: "Test User",
    });

    const mockFetch = vi.fn().mockResolvedValue(
      new Response(JSON.stringify({ ok: true }), { status: 200 })
    );
    vi.stubGlobal("fetch", mockFetch);

    const data = await apiFetch<{ ok: boolean }>("/api/v1/workspaces");
    expect(data.ok).toBe(true);

    const [, init] = mockFetch.mock.calls[0];
    const headers = init.headers as Headers;
    expect(headers.get("Authorization")).toBe("Bearer jwt-token-123");
  });

  it("clears session on 401 and surfaces formatted 422 validation errors", async () => {
    useAuthStore.getState().setSession("expired-token", {
      id: "u1",
      email: "test@example.com",
      full_name: "Test User",
    });

    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValueOnce(
        new Response(JSON.stringify({ detail: "Expired" }), { status: 401 })
      )
    );

    await expect(apiFetch("/api/v1/workspaces")).rejects.toBeInstanceOf(ApiError);
    expect(useAuthStore.getState().token).toBeNull();

    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValueOnce(
        new Response(
          JSON.stringify({ detail: [{ loc: ["body", "files"], msg: "Field required" }] }),
          { status: 422 }
        )
      )
    );

    await expect(apiFetch("/api/v1/workspaces/1/sources/upload")).rejects.toThrow(
      "files: Field required"
    );
  });
});

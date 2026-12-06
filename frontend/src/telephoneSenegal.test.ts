import { describe, expect, it } from "vitest";
import { validerEtFormaterSenegal } from "./telephoneSenegal";

describe("Validation téléphone Sénégal (+221)", () => {
  it("formate correctement un numéro mobile", () => {
    const res = validerEtFormaterSenegal("775544191");
    expect(res.numero).toBe("+221 77 554 41 91");
    expect(res.operateur).toBe("Orange");
  });

  it("rejette un préfixe invalide", () => {
    expect(() => validerEtFormaterSenegal("71 554 41 91")).toThrow();
  });
});

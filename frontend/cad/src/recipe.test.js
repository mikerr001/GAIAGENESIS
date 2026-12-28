import { describe, expect, it } from "vitest";
import { metresToMillimetres, normalizeRecipe, toProjectGeometry } from "./recipe.js";

describe("GAIAGENESIS CAD recipe boundary", () => {
  it("normalizes SI box dimensions without changing units", () => {
    const recipe = normalizeRecipe({
      contract_version: "1.0",
      units: "m",
      type: "box",
      dimensions: { length: 2.4, width: 1.2, height: 1.8 }
    });
    expect(recipe.dimensions).toEqual({ length: 2.4, width: 1.2, height: 1.8 });
  });

  it("normalizes cylinder dimensions", () => {
    const recipe = normalizeRecipe({
      contract_version: "1.0",
      units: "m",
      type: "cylinder",
      dimensions: { radius: 0.75, height: 2 }
    });
    expect(recipe.type).toBe("cylinder");
  });

  it("converts metres to millimetres explicitly", () => {
    expect(metresToMillimetres(1)).toBe(1000);
    expect(metresToMillimetres(0.025)).toBe(25);
  });

  it.each([0, -1, Infinity, NaN, 101])("rejects invalid box dimension %s", value => {
    expect(() => normalizeRecipe({
      contract_version: "1.0",
      units: "m",
      type: "box",
      dimensions: { length: value, width: 1, height: 1 }
    })).toThrow();
  });


  it("maps a box recipe into the project geometry contract", () => {
    expect(toProjectGeometry({
      contract_version: "1.0", units: "m", type: "box",
      dimensions: { length: 2.4, width: 1.2, height: 1.8 }
    })).toEqual({ shape: "rectangular", length_m: 2.4, width_m: 1.2, height_m: 1.8 });
  });

  it("maps cylinder radius to project diameter without unit ambiguity", () => {
    expect(toProjectGeometry({
      contract_version: "1.0", units: "m", type: "cylinder",
      dimensions: { radius: 0.75, height: 2 }
    })).toEqual({ shape: "cylindrical", diameter_m: 1.5, height_m: 2 });
  });

  it("rejects an unknown recipe rather than executing arbitrary code", () => {
    expect(() => normalizeRecipe({
      contract_version: "1.0",
      units: "m",
      type: "javascript",
      source: "process.exit(1)"
    })).toThrow(/Unsupported geometry primitive/);
  });

  it("rejects implicit or non-SI input units", () => {
    expect(() => normalizeRecipe({
      contract_version: "1.0",
      units: "mm",
      type: "box",
      dimensions: { length: 1000, width: 1000, height: 1000 }
    })).toThrow(/SI metre units/);
  });
});

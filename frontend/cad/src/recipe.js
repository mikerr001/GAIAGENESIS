export const MAX_DIMENSION_M = 100;

function positiveFinite(value, field, maximum = MAX_DIMENSION_M) {
  const number = Number(value);
  if (!Number.isFinite(number) || number <= 0 || number > maximum) {
    throw new RangeError(`${field} must be finite, greater than zero and no more than ${maximum} m`);
  }
  return number;
}

export function normalizeRecipe(input) {
  if (!input || typeof input !== "object" || Array.isArray(input)) {
    throw new TypeError("A geometry recipe object is required");
  }
  if (input.contract_version !== "1.0" || input.units !== "m") {
    throw new TypeError("Geometry contract 1.0 with SI metre units is required");
  }
  if (input.type === "box") {
    return {
      contract_version: "1.0",
      units: "m",
      type: "box",
      dimensions: {
        length: positiveFinite(input.dimensions?.length, "length"),
        width: positiveFinite(input.dimensions?.width, "width"),
        height: positiveFinite(input.dimensions?.height, "height")
      }
    };
  }
  if (input.type === "cylinder") {
    return {
      contract_version: "1.0",
      units: "m",
      type: "cylinder",
      dimensions: {
        radius: positiveFinite(input.dimensions?.radius, "radius", 50),
        height: positiveFinite(input.dimensions?.height, "height")
      }
    };
  }
  throw new TypeError(`Unsupported geometry primitive: ${String(input.type)}`);
}

export function metresToMillimetres(value) {
  const metres = positiveFinite(value, "dimension");
  return metres * 1000;
}


export function toProjectGeometry(input) {
  const recipe = normalizeRecipe(input);
  if (recipe.type === "box") {
    return {
      shape: "rectangular",
      length_m: recipe.dimensions.length,
      width_m: recipe.dimensions.width,
      height_m: recipe.dimensions.height
    };
  }
  return {
    shape: "cylindrical",
    diameter_m: recipe.dimensions.radius * 2,
    height_m: recipe.dimensions.height
  };
}

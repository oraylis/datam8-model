# Schema Reference and Compatibility

## Schema map

| Definition | Source |
| --- | --- |
| Solution paths and generator targets | [solution](../schema/solution.json) |
| Base collections | [base](../schema/base.json) |
| Entity, sources, mappings, relationships and transformations | [model](../schema/model.json) |
| Entity quality requirements | [quality](../schema/quality.json) |
| Attributes and history metadata | [attribute](../schema/attribute.json) |
| Folder metadata | [folder](../schema/folder.json) |
| Data types and mappings | [data type](../schema/data-type.json) |
| Data-source types and concrete sources | [data source](../schema/data-source.json) |
| Products and modules | [data product](../schema/data-product.json) |
| Properties, values and assignments | [property](../schema/property.json) |
| Zones | [zone](../schema/zone.json) |
| Plugin manifests, UI and capabilities | [plugin](../schema/plugin.json) |
| Shared IDs/definitions | [common](../schema/common.json) |
| Diagrams | [diagram](../schema/diagram.json) |

Read the source's `required`, `additionalProperties` and `$ref` constraints; a
field accepted by another branch is not necessarily accepted here.

## Source metadata location

`ExternalModelSource.metadataLocation` is an optional string identifying a source's
metadata location separately from its `sourceLocation`. Omitting it preserves the
existing source shape. The schema does not require a nonempty string or define
runtime lookup or fallback behavior; those semantics belong to the consumer.

## Plugin manifest contract

A manifest requires `id`, `version`, `entryPoint` and `capabilities`; `displayName`
is optional. There is no top-level `type` field, and undeclared properties remain
invalid. This matches the backend and frontend manifest types and the sample's
plugin manifests. UI field definitions still require their own `type`.

## Minimal solution descriptor

```json
{
  "schemaVersion": "2.0.0",
  "basePath": "Base",
  "modelPath": "Model",
  "pluginsPath": "Plugins",
  "generatorTargets": [
    {"name": "docs", "sourcePath": "Generate/docs", "outputPath": "Output/docs"}
  ]
}
```

This is a structural descriptor example. It is not a runnable solution without
the referenced Base, Model, Plugins and target files. See the
[sample](https://github.com/oraylis/datam8-sample-solution/tree/main) for a complete
concrete example; check its pinned consumer versions before running it.

## Consumer generation

The backend pins this repository as `datam8-model/`. Its
[build hook](https://github.com/oraylis/datam8-cli/blob/main/hatch_build_datamodel.py) generates Pydantic code into
`src/datam8_model` during builds. Follow the backend's `uv build` procedure and
inspect generated diffs. Do not patch generated Python as a substitute for schemas.

Frontend uses `submodules/datam8-generator/datam8-model/schema` and
`npm run generate:schema-types` to generate web schema types. Its hand-written
`packages/types` is a separate shared package. The implementation is
`scripts/generate-schema-types.mjs` in the
[frontend repository](https://github.com/oraylis/datam8-frontend/tree/main).

## Compatibility policy

Pin the exact commit/tag and record it with backend, frontend and sample revisions.
Adding a required field, narrowing a type or rejecting a previously allowed shape
requires coordinated consumers, fixtures and release notes. An optional field still
needs validation against readers using `additionalProperties: false`.

Structural validity is not complete model validity: reference resolution,
property interpretation and runtime semantics belong to the backend/selected target.
Verify compatibility with actual consumer tests.

## Quality requirements

An entity may carry [quality](../schema/quality.json) with a list of checks
and an optional `maxFailureRatePct` between 0 and 100. Check IDs are unique
within the entity. A check requires an execution mode and a definition.

- SQL definitions contain a nonblank expression and an optional dialect. SQL
  reaches the target unchanged. Express NULL handling in the expression when
  needed, for example `COALESCE(Amount >= 0, FALSE)`.
- Native definitions store a JSON object or a YAML or text string. A JSON
  object can contain nested objects, arrays and other JSON values.
  The generation target selects the adapter. Core does not interpret the value.
- Monitoring may use a SQL input query. It must return exactly one row with
  `checked_rows` (a nonnegative BIGINT-compatible integer) and `measured_value`
  (a finite number or NULL). The default `onEmpty: evaluate` evaluates that row.
  `no_data` reports NO_DATA for zero checked rows. Row checks on empty data
  report NO_DATA. Solutions provide table bindings and dependencies.
- Disabled checks do not run. Enabled defaults to true and severity defaults
  to error. Warning and info do not contribute to the quality gate.
- Enforcement can keep, drop, quarantine or fail. The default is quarantine
  for errors and keep otherwise. For a row with multiple violations, the
  precedence is fail, quarantine, drop, keep. Fail aborts before target and
  quarantine writes. The gate counts each input row with at least one error
  once, independently of routing, and fails strictly above the configured
  percentage after regular writes.

Unknown fields outside the native value are rejected. This contract replaces
the previous flat definition and reference metadata.

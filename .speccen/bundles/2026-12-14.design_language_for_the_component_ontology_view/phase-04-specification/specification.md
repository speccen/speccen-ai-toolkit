---
type: Specification
phase: "04 — Specification"
status: COMPLETE
description: Intent specification (reduced Markdown projection of specification.html)
---

# Design language for the component ontology view — Specification

[Index](../index.md) · [State](../STATE.md) · [Log](../log.md) · [HTML view](./specification.html) · [Reference — what was built](../phase-08-reference/reference.html)

---

Kind: refactoring · Mode: autonomous · Base: `03790dc` · Requirements: 9 · Tests: 10 rows (level light) · Delegated decisions: 20 · Binding ADRs pending: 7

## What the change builds

- A taxonomy role can have a colour: `"style": {"fill": "#RRGGBB"}`. The skill checks the colour.
- `components.json` gets the key `role_styles`. No earlier key changes.
- The default taxonomy gets the roles ClientApi and Generic, and a colour for each role.
- The view fills each box with the colour of its role. The text is black or white for contrast.
- The view draws tables as rectangles in the data colour (iteration 2: the Architect overrode the cylinder). The sidebar shows a Roles legend. The minimap shows the colours.

## Default colours

| Role | Fill | Text |
|---|---|---|
| ClientApi | `#ED7D31` | black |
| Client | `#70AD47` | black |
| Manager | `#FFC000` | black |
| Engine | `#FFC000` | black |
| ResourceAccess | `#ADB9CA` | black |
| Utility | `#7030A0` | white |
| Generic | `#7F6000` | white |
| Tables (box) | `#4472C4` | white |

## Decisions

- **DD-9** — The style is an optional key per taxonomy role; components.json carries it as role_styles (binding placeholder, MATERIAL — unconfirmed)
- **DD-10** — ClientApi is a new role before Client; it takes Controller and Endpoint (binding placeholder, MATERIAL — unconfirmed)
- **DD-11** — Generic is a role with no default rule; every role may call it (binding placeholder, MATERIAL — unconfirmed)
- **DD-12** — Schema is the Tables column in a fixed colour (shape overridden by the Architect: rectangles) (local — OVERRIDDEN by the Architect)
- **DD-13** — fill must match #RRGGBB; other keys are errors (binding placeholder)
- **DD-7, DD-8** — A taxonomy without styles still works; every format change is additive (binding placeholders)
- **DD-15** — The default fills are the legend's Office theme colours (local)
- **DD-16** — Only fill; one fill for every theme; text black or white by contrast (local)

## How it is built

1. Safety net and failing tests.
2. Validation and model key.
3. Default taxonomy.
4. View.
5. Documents and sample.

Full plan: [phase.md](./phase.md#implementation-plan).

## Requirements & acceptance scenarios

### Requirement R-1: Role styles are validated
The skill SHALL accept an optional `style` on a taxonomy role only when `style` is an object with exactly the key `fill`, and `fill` matches `#RRGGBB`.

#### Scenario: A valid style loads
- WHEN a role has `style: {"fill": "#FFC000"}`
- THEN `load_taxonomy` returns the taxonomy with that style

#### Scenario: A wrong style stops the run
- WHEN a role has `style` `"red"`, `{}`, `{"fill": "#FFF"}`, `{"fill": "#12345G"}` or an extra key
- THEN `load_taxonomy` raises `ValueError`, the script exits with code 2 and writes nothing

#### Scenario: Markup cannot pass
- WHEN a role has `{"fill": "</style>"}`
- THEN `load_taxonomy` raises `ValueError`

### Requirement R-2: The model carries the styles additively
The skill SHALL write `role_styles` (role name → style) to `components.json` for the styled roles, in taxonomy order, and SHALL keep the format id and every earlier key.

#### Scenario: Default taxonomy
- WHEN the default taxonomy is used
- THEN `role_styles` has 7 entries in taxonomy order with their fills

#### Scenario: No styles
- WHEN a taxonomy has no style
- THEN `role_styles` is `{}`

#### Scenario: Additive
- WHEN any taxonomy is used
- THEN `format` is `speccen.ontology.components/1` and every earlier key is present

### Requirement R-3: The default taxonomy covers the legend
The default taxonomy SHALL have the roles ClientApi, Client, Manager, Engine, ResourceAccess, Utility and Generic, in that order, with the legend fills.

#### Scenario: Controllers are Client APIs
- WHEN a class ends in `Controller` or `Endpoint`, also in folder `Clients/`
- THEN its role is ClientApi

#### Scenario: Functions stay Client
- WHEN a class ends in `Function`
- THEN its role is Client

#### Scenario: Generic by classification
- WHEN `classification.json` assigns Generic to a component
- THEN its role is Generic, and a call from a Manager or an Engine to it is allowed

### Requirement R-4: Component boxes show their role colour
The view SHALL fill each component box of a styled role with the role fill, and SHALL draw its text in black or white, whichever has the higher contrast.

#### Scenario: Styled role
- WHEN a Manager box is drawn
- THEN the box fill is `#FFC000` and the text is black

#### Scenario: Dark fill
- WHEN a Utility box is drawn
- THEN the text is white

#### Scenario: No style
- WHEN a box is unclassified, or its role has no style
- THEN the box keeps the neutral look of today

### Requirement R-5: Tables are rectangles in the data colour (amended in iteration 2)
The view SHALL draw every table node as a rectangle in the data colour `#4472C4`, for every taxonomy.

#### Scenario: Any taxonomy
- WHEN a custom taxonomy without styles is used
- THEN every table is a rectangle in `#4472C4`

### Requirement R-6: The page has a role legend
The view SHALL show a Roles legend: one swatch and name per styled role in taxonomy order, then Tables (a box).

#### Scenario: Default taxonomy
- WHEN the default taxonomy is used
- THEN the legend shows 7 roles, then Tables

#### Scenario: No styles
- WHEN a taxonomy has no style
- THEN the legend shows only Tables

### Requirement R-7: The minimap shows the colours
The minimap SHALL draw each box in its fill, and a box without a fill in grey.

#### Scenario: Minimap
- WHEN the minimap is drawn
- THEN the BookingManager box is `#FFC000`, a table is `#4472C4`, an unclassified box has no fill set

### Requirement R-8: The page stays safe and self-contained
The view SHALL set colours only through style properties, and the page SHALL embed the data with no unescaped `</` and load nothing from the network.

#### Scenario: Page
- WHEN `view.html` is rendered
- THEN it has `id="role-legend"`, the data holds `role_styles`, no unescaped `</` and no external URL

### Requirement R-9: Documents and sample are current
The skill page SHALL describe the style, `role_styles`, the new roles, the table colour and the legend, and the committed sample SHALL equal a fresh build.

#### Scenario: Sample
- WHEN the sample is built
- THEN BookingsController and EventsController are ClientApi, `role_styles` has 7 entries, and the files equal the committed ones

## Tests

Test Plan — kind refactoring, profile default, level light. See [phase.md](./phase.md#test-plan).

## Not covered

- A schema node. The Architect (review): a schema abstraction is drawn as a cylinder; the view has none yet (open item O-7).
- The look of the colours in the dark theme. Only the text contrast is proven.
- The pixels of the page. A headless render is checked by hand.
- An exact match with the original legend colours.
- The column order: ClientApi comes before Client.

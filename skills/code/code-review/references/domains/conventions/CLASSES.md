# Conventions — check classes

**Applies when:** Recon seeds Conventions ledger units, and when a reviewer or verifier names a class. The ids are stable: a ledger unit and a record refer to a class only by its id.

| id | name | what to check | source |
|---|---|---|---|
| `conventions.naming` | Naming | A name (file, type, function, variable, test, route) breaks the naming rule of the project or of its siblings. | sdd-code-analysis → Coding style (naming) |
| `conventions.error-handling` | Error handling | Errors are raised, wrapped or returned in another way than the project's rule (its error types, its result type, its logging rule). | sdd-code-analysis → Coding style (error handling) |
| `conventions.layer-boundary` | Layer or module boundary | The change crosses a boundary a rule sets: a forbidden import, a layer skipped, data access outside its module. | sdd-code-analysis → Architecture Overview; rule files |
| `conventions.dependency-use` | Dependency use | The change uses a library, client or helper in another way than the project's rule, or a second library for a job the project already does one way. | sdd-code-analysis → Technology constraints |
| `conventions.idiom` | Project idiom | The change does a recurring job (validation, configuration, dependency injection, async calls) in another way than the project's written or inferred idiom. | sdd-code-analysis → Coding style (patterns) |
| `conventions.test-convention` | Test convention | A test breaks the project's test rules: its location, naming, fixtures, markers or assertion style. | sdd-code-analysis → Test conventions |
| `conventions.formatting-layout` | Formatting and layout | Layout a rule file or settings file sets and that no CI step enforces: file structure, ordering, line length, imports. | `.editorconfig` and formatter settings |
| `conventions.documentation` | Documentation convention | A doc comment, README section or changelog entry the project's rules require is missing or breaks its format. | rule files (contributing guides) |

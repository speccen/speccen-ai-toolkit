# Operation sequence diagrams

The behaviour layer of the system ontology shows a generated sequence diagram for each operation. The Architect
confirmed this scope on 2026-12-25.

## Why

A page made by hand showed the import operation of a real codebase as a diagram: which component does what, in which
order, under which condition, and where the operation stops. The Architect wants the ontology to generate this
diagram. Today `view.html` of the behaviour layer shows the same facts only as an indented call tree and as tables.

The codebase of that page cannot be scanned today: the components scan stops with "would contain a configuration
value; nothing was written".

## What to deliver

1. **A diagram for each operation** in `view.html` of the behaviour layer:
   - a lane for each component that takes part;
   - the calls between the lanes, in the order of the code, with the name of the method;
   - the conditions: a call that is made only under a condition, and a choice between calls;
   - the places where the operation stops, with the condition and with what is returned or thrown;
   - the steps inside a called component, when the scan knows them;
   - events and their handlers.
2. **Rules on the steps.** Each step links to its rules on the page. A fault that the caller ignores is visible in
   the diagram as a problem. A check that stops the operation and that has no rule says so.
3. **A codebase with configuration values can be scanned.** The scan no longer refuses to write because a name or a
   condition in the code holds the same text as a configuration value. It leaves the value out. A configuration
   value is never written.
4. **Example pages.** The example ontology shows the diagrams for all its operations. Extend the invented sample only
   when a case above has no example.
5. **A comparison with the page made by hand.** Generate the diagram of the import operation for the real codebase,
   outside the repository, and compare it step by step with the page made by hand. Record in general words what the
   generated diagram has, and what it does not have and why. The files are local, and are not named here.
6. **Documentation.** The behaviour skill and the components skill, and `README.md` and `ARCHITECTURE.md` where they
   describe the view.

## Decisions already taken by the Architect

- The diagram is generated from the facts of the scan. No text is guessed. A step shows the condition of the code when
  there is no statement for it.
- The ontology records facts with provenance, not verdicts.
- A manager may call an access component directly. Never show that as a problem.
- Colours: a problem is red-like, and the colours of the rule kinds keep their meaning.

## Limits

- Python standard library only. No new dependency. The page needs no network.
- The scan reads C# as text. When it is not certain, the diagram says so.
- Existing rule ids and call records do not change. Changes to the formats are additive.
- Name no client and no real codebase: this repository is public.
- Tests: each test names the bug it catches. Stop when a round finds nothing serious.
- The tests must also pass with Linux line endings: the committed examples are compared byte by byte.

## Not in this step

The "As documented" view; the code graph; rules on the component map; `transaction` rules; short labels written by a
person or an agent for a condition.

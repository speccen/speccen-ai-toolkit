---
type: "Summary"
kind: "rules"
codebase: "harbour_events"
description: "Rules of harbour_events in plain English, read from code and comments, and the places where code and comments disagree"
---

# Rules read from code and comments — harbour_events

7 rules · 3 differences · 1 closed · 0 to check again. Format `speccen.ontology.rules-reading/1`.

An agent read the code and its comments, and wrote each rule and difference with a proof. A script checks at each build that the text of the proof is in the file. Nobody ran the application. So each rule is inferred, and each difference is a probable one until a person looks at it.

**Scope.** Only these subjects were read: Booking of seats; Notice to the caterer; Check-in at the door.

## Differences

A difference is a place where a comment or a name says something else than the code does.

### The code is probably wrong

#### <a id="d=HE-1"></a>HE-1 — The mail service has no base address

- **Subject:** Notice to the caterer
- **The comment or name says:** The base address comes from the setting Mail:BaseUrl ([examples/components-ontology/src/Access/MailAccess.cs:11](../../../../../examples/components-ontology/src/Access/MailAccess.cs#L11))
- **The code does:** No code reads this setting, and the registration of the client sets no address ([examples/components-ontology/src/Program.cs:25](../../../../../examples/components-ontology/src/Program.cs#L25))
- **Effect:** Probably no mail is sent, and a user sees no error. Not checked: code outside this repository that sets the address.
- **Issue:** HARBOUR-12

### The comment is wrong or old

#### <a id="d=HE-3"></a>HE-3 — A cancelled booking is not removed

- **Subject:** Booking of seats
- **The comment or name says:** The method removes the booking ([examples/components-ontology/src/Access/BookingAccess.cs:38](../../../../../examples/components-ontology/src/Access/BookingAccess.cs#L38))
- **The code does:** The method changes the status only ([examples/components-ontology/src/Access/BookingAccess.cs:38](../../../../../examples/components-ontology/src/Access/BookingAccess.cs#L38))
- **Effect:** None for a user. A developer can think that the row is gone.

### The code is not used

#### <a id="d=HE-4"></a>HE-4 — Nobody can join the waitlist

- **Subject:** Booking of seats
- **The comment or name says:** The booking operations are book, cancel and join the waitlist ([examples/components-ontology/src/Managers/BookingManager.cs:14](../../../../../examples/components-ontology/src/Managers/BookingManager.cs#L14))
- **The code does:** No controller and no other class calls JoinWaitlist ([examples/components-ontology/src/Managers/BookingManager.cs:57](../../../../../examples/components-ontology/src/Managers/BookingManager.cs#L57))
- **Effect:** A user cannot join a waitlist. Not checked: an application in another repository.

## Closed

These differences are solved or withdrawn. Their keys are not used again.

- <a id="d=HE-2"></a>HE-2: The comment about the opening time of the door was corrected.

## Rules

### Booking of seats

- <a id="r=read:945b998a"></a>A booking has at most 10 seats. ([examples/components-ontology/src/Managers/BookingManager.cs:34](../../../../../examples/components-ontology/src/Managers/BookingManager.cs#L34)) · rule `reject:BookingManager.Book#7f171a30` of the [behaviour layer](../../behaviour/harbour_events/summary.md)
- <a id="r=read:8fed4956"></a>Each seat costs 25. The type of the ticket does not change the price. ([examples/components-ontology/src/Engines/PricingEngine.cs:10](../../../../../examples/components-ontology/src/Engines/PricingEngine.cs#L10))
- <a id="r=read:723faf21"></a>When no seat is left, the system cancels the new booking and gives the error to the caller. ([examples/components-ontology/src/Managers/BookingManager.cs:44](../../../../../examples/components-ontology/src/Managers/BookingManager.cs#L44)) · rule `sequence:BookingManager.Book@catch#93feee0a` of the [behaviour layer](../../behaviour/harbour_events/summary.md)
- <a id="r=read:05291ddf"></a>Only a booking with a price above zero gets an invoice. ([examples/components-ontology/src/Managers/BookingManager.cs:47](../../../../../examples/components-ontology/src/Managers/BookingManager.cs#L47)) · rule `gate:BookingManager.Book->BillingManager.Invoice#2425a422` of the [behaviour layer](../../behaviour/harbour_events/summary.md)
- <a id="r=read:9f538011"></a>A cancelled booking stays in the database with the status "cancelled". ([examples/components-ontology/src/Access/BookingAccess.cs:38](../../../../../examples/components-ontology/src/Access/BookingAccess.cs#L38)) · rule `transition:Booking.StatusCode->cancelled@BookingAccess.Cancel` of the [domain layer](../../domain/harbour_events/summary.md)

### Notice to the caterer

- <a id="r=read:2f1268bd"></a>An order of meals stays valid when the notice to the caterer fails. The system writes a warning in its log. ([examples/components-ontology/src/Managers/CateringManager.cs:89](../../../../../examples/components-ontology/src/Managers/CateringManager.cs#L89)) · rule `failure:CateringManager.Order->MailAccess.SendCateringNotice@exception#91fe0980` of the [behaviour layer](../../behaviour/harbour_events/summary.md)

### Check-in at the door

- <a id="r=read:5ad7b9b9"></a>The system writes a check-in for a booking and a session. It does not check if the booking is cancelled. ([examples/components-ontology/src/Managers/CheckInManager.cs:25](../../../../../examples/components-ontology/src/Managers/CheckInManager.cs#L25))

# Module 1 – User Authentication Testing

## Test Execution Results

| Test ID| Test Scenario               | Expected Result                        | Actual Result                    | Status|
|--------|-----------------------------|----------------------------------------|----------------------------------|-------|
| TC01   | Open Profile Page           | Profile page should load successfully  | Profile page loaded successfully | PASS  |
| TC02   | View Profile Details        | User details should be displayed       | User details displayed correctly | PASS  |
| TC03   | Update Bio                  | Bio should be saved successfully       | Bio saved successfully           | PASS  |
| TC04   | Refresh Profile             | Updated bio should remain visible      | Updated bio remained visible     | PASS  |
| TC05   | Logout                      | User should be logged out              | Logout successful                | PASS  |
| TC06   | Access Profile Without Login| User should be redirected to login page| Redirected to login page         | PASS  |
| TC07   | Login with Invalid Password | Error message should be displayed      | Error message displayed          | PASS  |
| TC08   | Login with Correct Password | User should log in successfully        | Login successful                 | PASS  |

## Summary

- Total Test Cases: 8
- Passed: 8
- Failed: 0
- Blocked: 0

**Overall Status: PASS**



# Module 2 – Social Feed Testing

## Test Execution Results

| Test ID | Test Scenario | Expected Result | Actual Result | Status |
|---|---|---|---|---|
| TC09 | Open Feed | Feed page should load successfully | Feed loaded successfully | PASS |
| TC10 | Create a Text Post | Post should be published successfully | Post published successfully | PASS |
| TC11 | View Published Post | Published post should appear in feed | Post appeared in feed | PASS |
| TC12 | Refresh Feed | Published post should remain visible | Post remained visible | PASS |
| TC13 | Create Empty Post | Empty post should not be published | Empty post was rejected | PASS |
| TC14 | Create Long Post | System should handle long content appropriately | Long post was rejected | PASS |
| TC15 | Like a Post | Post should get liked | Post liked successfully | PASS |
| TC16 | Unlike a Post | Like should be removed | Like removed successfully | PASS |
| TC17 | Like Count | Like count should update correctly | Like count updated correctly | PASS |
| TC18 | Comment on a Post | User should be able to comment | Comment feature unavailable | N/A |
| TC19 | Edit a Post | User should be able to edit a post | Edit option unavailable | N/A |
| TC20 | Delete a Post | User should be able to delete a post | Delete option unavailable | N/A |
| TC21 | Navigate Away and Return | Published post should remain visible | Post remained visible | PASS |
| TC22 | Multiple Posts | Multiple posts should appear in feed | Both posts appeared successfully | PASS |
| TC23 | Post Order | Latest post should appear first | Latest post appeared first | PASS |
| TC24 | Post Persistence | Posts should remain available after re-login | Posts remained visible after re-login | PASS |
| TC25 | Like Status After Refresh | Like status should remain correct | Like status remained correct | PASS |
| TC26 | Feed Scrolling | User should be able to scroll through posts | Feed scrolling worked correctly | PASS |
| TC27 | Spaces-only Post | Spaces-only post should not be published | Spaces-only post was rejected | PASS |
| TC28 | Post Without Login | Unauthenticated users should not be able to publish posts | Post publishing was prevented | PASS |

## Module 2 – Summary

- Total Test Cases: 20
- Passed: 17
- Failed: 0
- Not Applicable: 3

**Overall Status: PASS**

## Observations

- Feed and post creation functionalities worked successfully.
- Like and unlike functionalities worked correctly.
- Post ordering and persistence worked correctly.
- Empty and spaces-only posts were rejected.
- Long post submission was rejected.
- Comment, edit and delete options were unavailable during testing.


## Module 3 – Real-Time Messaging

**Testing Type:** Manual Functional Testing

| Test ID | Test Scenario | Expected Result | Actual Result | Status |
|---|---|---|---|---|
| TC29 | Open Messages Page | Messages page should open successfully. | Messages page opened successfully. | PASS |
| TC30 | View Conversations | Existing conversations should be displayed. | Conversation list displayed successfully. | PASS |
| TC31 | Open a Conversation | Selected conversation should open successfully. | Conversation opened successfully. | PASS |
| TC32 | Reconnect Chat | Chat should reconnect successfully. | Chat reconnected successfully using Daphne server. | PASS |
| TC33 | Send Message | User should be able to send a message. | Message sent successfully. | PASS |
| TC34 | Receive Message | Recipient should receive the message. | Message received successfully. | PASS |
| TC35 | Real-Time Message Delivery | Messages should be delivered in real time. | Messages delivered between two accounts. | PASS |
| TC36 | WebSocket Connection Stability | Chat connection should remain active without unexpected disconnection. | Connection disconnected after approximately 5 seconds. | FAIL |
| TC37 | Message Persistence | Messages should remain visible after refreshing the conversation. | Previous messages remained visible after refresh. | PASS |
| TC38 | Empty Message Validation | Empty messages should not be sent. | Empty messages were rejected. | PASS |
| TC39 | Whitespace-only Message Validation | Spaces-only messages should not be sent. | Spaces-only messages were rejected. | PASS |
| TC40 | Typing Indicator Display | Typing indicator should appear when another user is typing. | Typing indicator displayed successfully. | PASS |
| TC41 | Typing Indicator Disappears | Typing indicator should disappear when the user stops typing. | Typing indicator disappeared successfully. | PASS |
| TC42 | Unread Message Counter | Unread message count should be displayed. | Unread message counter displayed successfully. | PASS |
| TC43 | Reset Unread Counter | Unread counter should reset after opening the conversation. | Unread counter disappeared after opening the conversation. | PASS |
| TC44 | Unauthorized Conversation Access | Non-participants should not access private conversations. | Unauthorized access was denied. | PASS |

### Module 3 Test Summary

| Status | Count |
|---|---:|
| PASS | 15 |
| FAIL | 1 |
| BLOCKED | 0 |
| N/A | 0 |
| **Total** | **16** |

### Automated follow-up — 2 December 2026

The tables above retain the original manual outcomes. TC36 has not been changed
to PASS without a fresh browser retest.

- Reproduced a consumer crash from malformed JSON and added payload validation
  so rejected frames do not terminate the connection or create messages.
- Added client keepalives, bounded reconnect attempts and timer cleanup. Drafts
  are retained; messages with uncertain delivery are not resent automatically.
- Django isolated suite: **54 discovered, 49 passed, 5 PostgreSQL-only migration
  tests skipped**, using `python manage.py test --settings=config.test_settings`.
- Client connection tests: **5 passed**, using
  `node --test testing/chat_connection.test.cjs` with a controlled transport/clock.
- The server idle test checks delivery after six seconds of inactivity, exceeding
  the interval described in TC36. No browser, proxy, Redis or live PostgreSQL
  stability result is claimed by these automated checks.
- TC18–TC20 remain N/A: comments, editing and deletion were unavailable in the
  recorded feed scope. They are separate features, not failed execution tests.

For the manual TC36 retest, restart Daphne, refresh both users' chat pages, leave
the conversation idle for at least a minute, and send messages both ways. Then
interrupt and restore connectivity, verify reconnection and draft preservation,
and check that messages are not duplicated. Record the actual result separately.


## Module 4 – Study Resources

**Testing Type:** Manual Functional Testing  
**Testing Role:** Software Tester  
**Status:** Completed

| Test ID | Test Scenario | Expected Result | Actual Result | Status |
|---|---|---|---|---|
| TC45 | Open Resource Directory | Resource directory should load successfully. | Resource directory loaded successfully. | PASS |
| TC46 | Submit Resource | Student should be able to submit a valid resource. | Resource was submitted successfully. | PASS |
| TC47 | Student-only Submission | Only Student accounts should be allowed to submit resources. | Non-student accounts were prevented from submitting resources. | PASS |
| TC48 | Unverified Student Submission | Unverified students should not be allowed to submit resources. | Submission was not allowed. | PASS |
| TC49 | Resource Owner Assignment | Submitted resource should be assigned to the logged-in user. | Resource contributor was correctly assigned to user1@gmail.com. | PASS |
| TC50 | Resource Persistence After Login | Submitted resources should remain available after logout and login. | Previously submitted resource remained available. | PASS |
| TC51 | Logged-out Resource Access | Logged-out users should not access protected resource pages. | User was redirected to the login page. | PASS |
| TC52 | Deleted / Unavailable Resource Access | Accessing a non-existing resource ID should return 404. | Correct 404 response displayed for resource ID 999999. | PASS |
| TC53 | Resource Search | Search should return matching resources. | Search results displayed correctly. | PASS |
| TC54 | Category Filtering | Resources should be filtered according to the selected category. | Selected category filtering worked correctly. | PASS |
| TC55 | Hidden / Unapproved Resource Visibility | Unapproved resources should not be visible to normal students. | Resource disappeared from the directory after approval was disabled. | PASS |
| TC56 | Resource Ownership Access Control | Users should not be able to edit or delete resources belonging to others. | Edit and delete options were not available for other users' resources. | PASS |
| TC57 | Resource Form Validation | Empty fields, invalid URLs and very long inputs should be validated. | Invalid inputs were rejected correctly. | PASS |

### Module 4 Testing Summary

- Total Test Cases: 13
- Passed: 13
- Failed: 0
- Blocked: 0

**Overall Result: PASS**

Module 4 – Study Resources manual functional testing completed successfully.

# Module 5 – Events Testing

**Module:** Events  
**Tester:** Akeesha Shaini  
**Role:** Manual Functional Tester  
**Status:** Partially Completed

## Test Cases

| Test ID | Test Scenario | Expected Result | Actual Result | Status |
|---|---|---|---|---|
| TC-EVT-001 | Events page loading | Events page should load successfully. | Events page loaded successfully. | PASS |
| TC-EVT-002 | Event creation form | Authorized organisation account should access the creation form. | Creation form displayed successfully. | PASS |
| TC-EVT-003 | Event creation | Valid event details should be saved successfully. | Event created successfully and redirected to detail page. | PASS |
| TC-EVT-004 | Event persistence | Created event should remain stored in the database. | Event record found in database. | PASS |
| TC-EVT-005 | Event detail page | Selected event details should be displayed. | Event title, description, location and banner displayed. | PASS |
| TC-EVT-006 | Upcoming events | Upcoming events should appear in the listing. | Created event was not displayed. | FAIL |
| TC-EVT-007 | Past events | Past events should appear when selecting the past filter. | URL changed but page content remained unchanged. | FAIL |
| TC-EVT-008 | Event search | Matching events should be displayed. | Search functionality could not be verified successfully. | FAIL |
| TC-EVT-009 | Event date display | Start and end dates should be displayed correctly. | Date and time were missing on the detail page. | FAIL |
| TC-EVT-010 | RSVP availability | Student accounts should have access to RSVP functionality. | RSVP unavailable message displayed. | FAIL |

## Pending Test Cases

The following tests require further verification after integration issues are resolved.

- TC-EVT-011 – RSVP cancellation
- TC-EVT-012 – Duplicate RSVP prevention
- TC-EVT-013 – Empty field validation
- TC-EVT-014 – Invalid event date validation
- TC-EVT-015 – Event description validation
- TC-EVT-016 – Organizer dashboard
- TC-EVT-017 – Event ownership
- TC-EVT-018 – Unauthorized event modification
- TC-EVT-019 – Event visibility after logout/login
- TC-EVT-020 – Invalid event ID handling
- TC-EVT-021 – User role restrictions

**Overall Status:** Partially Completed.

Further testing is required after the identified integration defects are resolved.

# Module 5 – Events Bug Reports

## EVT-BUG-001 – Events Not Displayed in Listing

**Severity:** High

**Description:**  
Successfully created events are stored in the database but are not displayed on the main Events listing page.

**Expected Result:**  
Created events should appear in the appropriate event listing.

**Actual Result:**  
The page displays "Good things are on their way" even though an event exists in the database.

**Status:** Identified – Requires Developer Investigation.

## EVT-BUG-002 – Past Events Filter Not Working

**Severity:** Medium

**Description:**  
Selecting the Past Events filter changes the URL but does not update the page content.

**Expected Result:**  
Past events should be displayed.

**Actual Result:**  
The same empty-state content remains visible.

**Status:** Identified – Requires Developer Investigation.

## EVT-BUG-003 – Event Date and Time Not Displayed

**Severity:** Medium

**Description:**  
Event start and end dates are not displayed on the event detail page.

**Expected Result:**  
The event date and time should be displayed correctly.

**Actual Result:**  
The When section is empty.

**Technical Observation:**  
The Event model contains `start_date` and `end_date`, while the detail template references `event.date`.

**Status:** Identified – Requires Developer Investigation.

## EVT-BUG-004 – RSVP Functionality Unavailable

**Severity:** High

**Description:**  
Student accounts cannot access the expected RSVP functionality.

**Expected Result:**  
Eligible students should be able to RSVP to upcoming events.

**Actual Result:**  
The detail page displays "RSVP is unavailable for this account."

**Technical Observation:**  
The detail template expects `can_rsvp`, `is_attending` and `rsvp_count`, but the inspected view does not provide these context values.

**Status:** Identified – Requires Developer Investigation.

## EVT-BUG-005 – Event URL Configuration Requires Verification

**Severity:** High

**Description:**  
The inspected `events/urls.py` output showed an incorrectly formatted event detail route declaration.

**Expected Result:**  
Event creation and event detail routes should be separately defined and accessible.

**Actual Result:**  
The displayed source output requires correction or verification.

**Status:** Requires Developer Verification.


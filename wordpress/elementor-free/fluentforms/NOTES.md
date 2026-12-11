# Fluent Forms import: Request a Quote

Files in this folder:

- `quote-form-import.json`: one Fluent Forms form, "Request a Quote". Import it under Fluent Forms › Tools › Import Forms.
- No `contact-form-import.json`. The Next.js Contact page (`src/app/contact/page.tsx`) has no form, only phone and email links, so there was nothing to convert.

The JSON was built from the Elementor form in `templates/page-request-a-quote.json`. Wording was checked against the Next.js quote form (`src/components/quote/QuoteForm.tsx`, `src/lib/quote/schema.ts`, `src/lib/quote/options.ts`).

## Source used for the format

The official plugin repository is `github.com/fluentform/fluentform`. The `WPManageNinja/fluentform` repository is not public. The newest tag there is **v6.2.17**. No 6.2.18 tag has been published, so 6.2.17 is the version that was read. Nothing in the import path suggests 6.2.18 changes it. The code was only read, never run.

| What | File in fluentform/fluentform |
|---|---|
| Export envelope, `[ { title, status, form_fields{fields,submitButton}, has_payment, type, metas[] } ]` with each meta `value` stored as a JSON string | `app/Services/Transfer/TransferService.php` (`exportForms`, `importForms`) |
| How import cleans the file for users without `unfiltered_html`: `wp_kses_post` on every string, autocomplete tokens limited to a list, executable `date_config` dropped | same file (`sanitizeJsonNode`, `sanitizeFieldAttributes`) and `app/Services/FormBuilder/AutocompleteTokens.php` |
| Field element shapes (`input_text`, `input_email`, `textarea`, `input_number`, `select`, `input_radio`, `input_checkbox`, `input_date`, `custom_html`, `section_break`, `terms_and_condition`, `container`, `form_step`, `input_file`, `input_image`) | `app/Services/FormBuilder/DefaultElements.php` |
| Submit button shape (`submitButton` with `button_ui`, `normal_styles`, `hover_styles`) and a full exported form with `metas` | `app/Models/Traits/PredefinedForms.php` (blank/login form JSON) and `app/Hooks/Handlers/ActivationHandler.php` |
| `formSettings` defaults (confirmation, restrictions, layout) | `app/Models/Form.php` (`getFormsDefaultSettings`) |
| Redirect confirmation: `redirectTo: "customUrl"` + `customUrl` | `app/Modules/Form/FormHandler.php` and `app/Services/Settings/Validator/Confirmations.php` |
| Notification shape; one `notifications` meta row per email | `resources/assets/admin/components/settings/Notifications.vue` (mock) and `app/Modules/MCP/Tools/NotificationTools.php` |
| `sendTo.type: "field"` sends to the value of the named input; From name is used only if From email is set; Reply-To must be a valid email after smartcodes are parsed | `app/Services/FormBuilder/Notifications/EmailNotification.php` (`getSendAddresses`, header building) |
| Help text below the input: `layout.helpMessagePlacement: "under_input"` | `app/Services/FormBuilder/Components/BaseComponent.php` and `resources/assets/admin/components/settings/FormSettings/Layout.vue` |
| Conditional logic format and server-side check (hidden fields are skipped in validation) | `app/Services/ConditionAssesor.php` and `app/Services/Parser/Extractor.php` |
| Honeypot setting is global only (`_fluentform_global_form_settings` › `misc.honeypotStatus`), off by default | `app/Modules/Form/HoneyPot.php` and `app/Hooks/Handlers/ActivationHandler.php` |
| What the free plugin offers | `app/Modules/Component/Component.php` (`getDisabledComponents`) and the render hooks in `Component.php` around line 910 |

## Free vs Pro: what was checked

- **Multi-step (`form_step`) is Pro only.** `getDisabledComponents()` always marks it "not available with the free version". The free plugin has no renderer for `form_step`, `step_start` or `step_end`. If a form with a `stepsWrapper` were imported, the free plugin would print no step pages and no submit button, because the button is printed by `step_end`. So the form is **one page with four numbered sections** (section breaks titled "1. Pickup and delivery" … "4. Contact and review", each with the description "Step 1 of 4" and so on). If Fluent Forms Pro is added later, Form Step fields can be put in front of sections 2, 3 and 4 in the editor.
- **File upload (`input_file`) and image upload (`input_image`) are Pro only.** They are always disabled and have no free renderer. The photo upload has been removed. Section 3 now tells customers to email up to 5 photos to support@jmtenterprise.net after they send the request. The customer confirmation email says the same.
- **Phone field (`phone`) is Pro only** when Pro is not installed. Phone uses a plain text input (`input_text`, autocomplete `tel`).
- Free elements used: `input_text`, `input_email`, `textarea`, `input_number`, `select`, `input_radio`, `input_checkbox`, `input_date`, `custom_html`, `section_break`, `terms_and_condition`, `container` (2, 3 and 4 columns). Conditional logic and email notifications are free.

## Field mapping

Field names (`attributes.name`) match the Elementor `custom_id`s. All 46 are unique; this was checked with a script. "Req" means required.

| Elementor field (type) | Fluent element | Name | Req | Notes |
|---|---|---|---|---|
| step "Pickup and delivery" + step1_heading | section_break | – | – | "1. Pickup and delivery" / "Step 1 of 4" |
| What do you need? (select) | select | service_type | yes | placeholder "Choose a service"; 8 options as in Elementor |
| Is this for you or a business? (radio) | input_radio | customer_type | yes | Individual / Business |
| Company name (optional) (text) | input_text | company_name | no | shown only when Business is chosen (as in Next.js) |
| Pickup address legend (html) | custom_html `<h3>` | – | – | class `jmt-quote-legend` |
| Street address / Apt / unit (optional) | container 66.67/33.33, input_text ×2 | pickup_street, pickup_unit | yes / no | |
| City / State / ZIP code | container 50/25/25: input_text, select, input_text | pickup_city, pickup_state, pickup_zip | yes | State placeholder "–", 51 options |
| Extra stops (optional) (textarea) + hint | textarea + help text | extra_stops | no | hint is shown below the box |
| Drop-off address block | same as pickup | dropoff_street, dropoff_unit, dropoff_city, dropoff_state, dropoff_zip | as pickup | |
| Requested timing legend + timing hint | custom_html ×2 | – | – | same wording |
| Preferred date (radio) | input_radio | date_mode | yes | label "As soon as possible (Same-day depends on JMT's availability)", value "As soon as possible"; "Choose a date" |
| Requested date (optional) (date) + hint | input_date (m/d/Y) | requested_date | **yes when shown** | shown only when "Choose a date" is picked; label is now "Requested date" |
| Requested time of day (radio) | input_radio | time_window | yes | Flexible / Morning / Afternoon / Evening |
| step "Items and access" + heading | section_break | – | – | "2. Items and access" / "Step 2 of 4" |
| Item 1 legend | custom_html `<h3>` | – | – | |
| What is it? / Quantity | container 75/25: input_text, input_number | item_description, item_quantity | yes | placeholder kept; quantity default 1, min 1, max 999 |
| Do you know the size or weight? (radio) | input_radio | item_size_known | yes | default "Not sure"; option labels as in Elementor |
| Length / Width / Height / Units | container 25×4 | item_length, item_width, item_height, item_dimension_unit | no | shown only when "Yes, I'll add what I know" is picked (as in Next.js); units default "inches" |
| Estimated weight / Units | container 66.67/33.33 | item_weight, item_weight_unit | no | same condition; units default "lb" |
| Item 1 handling (checkbox) | input_checkbox, label hidden | item_handling | no | Fragile / Oversized or very heavy |
| Other items (optional) + hint | textarea + help text | other_items | no | |
| Vehicle preference + hint | input_radio + help text | vehicle | yes | Car / Pickup truck / Cargo van / Box truck / Not sure |
| Do you need help loading or unloading? + hint | input_radio + help text | loading_help | yes | Yes / No / Not sure |
| Access at pickup legend | custom_html | – | – | |
| Are there stairs? | input_radio | pickup_access_stairs | yes | |
| Floor number (optional) + hint | input_text + help text | pickup_access_floor | no | |
| Elevator access | input_radio | pickup_access_elevator | yes | |
| Parking or access restrictions (optional) + hint | textarea + help text | pickup_access_parking | no | |
| Access at drop-off legend | custom_html | – | – | |
| Drop-off access (checkbox) + hint | input_checkbox (label hidden) + help text | dropoff_same_access | no | "Same stairs and elevator access as pickup" |
| Are there stairs? (optional) / Floor / Elevator (optional) / Parking | input_radio, input_text, input_radio, textarea | dropoff_access_stairs, dropoff_access_floor, dropoff_access_elevator, dropoff_access_parking | no | always shown (see differences) |
| Special handling instructions (optional) | textarea | special_instructions | no | |
| step "Photos" + heading | section_break | – | – | "3. Photos" / "Step 3 of 4" |
| photos_intro + Item photos (upload) + photos_hint | custom_html | – | – | upload replaced by "email your photos" text |
| Additional notes (optional) | textarea | photo_notes | no | |
| step "Contact and review" + heading | section_break | – | – | "4. Contact and review" / "Step 4 of 4" |
| Your name | input_text | name | yes | |
| Phone / Email | container 50/50: input_text, input_email | phone, email | yes | email is validated as an email address |
| How should JMT contact you? | input_radio | preferred_contact | yes | default "Either" |
| Acknowledgement (acceptance) | terms_and_condition (checkbox) | acknowledged | yes | exact acknowledgement wording |
| privacy_note (html) | custom_html | – | – | same text and link |
| website (honeypot) | – | – | – | uses the Fluent Forms global honeypot instead (see setup) |
| Button "Send quote request" | submitButton | – | – | #c8161a, hover #b00a0c, white text, pill shape, full width |

Error messages for required fields use the Next.js wording where it has one, for example "Choose a service.", "Enter the street address.", "Tell us about stairs, or choose Not sure." and "Please confirm you understand this is a request, not a booking.". Other fields use "This field is required.".

## Settings included in the file

- **Confirmation:** redirect to `https://jmtenterprise.net/request-received/` (`redirectTo: customUrl`).
- **Layout:** labels on top, help text below inputs, inline errors, form CSS class `jmt-quote-form`, so `jmt-site.css` can style it.
- **Email 1, "Admin Notification Email":** to support@jmtenterprise.net. From "JMT Enterprise website" <noreply@jmtenterprise.net>, Reply-To `{inputs.email}`. Subject "New quote request from {inputs.name}". Body is `{all_data}` plus the submission date, page URL, IP and a link to the entry. This stands in for Elementor's date/time/page/IP metadata.
- **Email 2, "Customer Confirmation Email":** sent to the address typed in the `email` field. From "JMT Enterprise" <noreply@jmtenterprise.net>, Reply-To support@jmtenterprise.net. Subject "We received your quote request – JMT Enterprise". The body is the Elementor text, with `{all_data}` as the copy of their answers and an added line about emailing photos.
- `_primary_email_field` = `email`.

## Differences from the Elementor and Next.js versions, and why

1. **One page instead of 4 steps.** Form Step is Pro only (see above). The four numbered section breaks keep the same order and headings.
2. **No photo upload.** File and image upload are Pro only. Customers are asked to email photos instead. Elementor and Next.js had 5 photos, 10 MB each, JPEG/PNG/WebP. That limit is now in the help text only and nothing enforces it.
3. **Conditional fields, as in Next.js** (Elementor could not do this). Company name appears only for Business. The size and weight fields appear only after "Yes, I'll add what I know". Requested date appears only after "Choose a date", and then it is required, which matches the Next.js rule. Fluent Forms skips validation for hidden fields on the server.
4. **Drop-off access is not conditional.** Hiding the drop-off stairs, floor and elevator questions when "Same … as pickup" is ticked would need a rule on a checkbox. Fluent's server-side check treats an unticked checkbox as missing (`ConditionAssesor::assess` returns false when the field is absent). So, as in Elementor, these questions stay visible and optional, with the hint "If you ticked this, you can skip…".
5. **Pickup elevator stays required,** as in Elementor. Next.js asked it only when there were stairs or a floor above 1. Copying that would need an OR of two conditions with a numeric comparison. It was left simple.
6. **Hints are field help text** shown under the input. Elementor used separate HTML widgets for them. The text is the same.
7. **Honeypot is not in the file.** Fluent Forms has no per-form honeypot. It is one global switch, and it is off by default.
8. **The Elementor "success" and error messages** (shown on the same page) are not used, because the form redirects. "Thank you. Your quote request has been received." is kept as the confirmation message in case someone switches the confirmation to "Same page".
9. **Not carried over from Next.js,** as with Elementor: repeating items and stops, the review screen, saved drafts, reference numbers, Turnstile and rate limiting.
10. **Styling** (fonts, field borders, colours) is not part of the import, apart from the button colours and the CSS class. Use `jmt-site.css` or Fluent Forms › Styler, which needs Pro.

## Setup after import

1. Fluent Forms › Tools › Import Forms › choose `quote-form-import.json` › Import.
2. **Turn on the honeypot:** Fluent Forms › Global Settings › General › **Miscellaneous** › "Enable Honeypot Security" = on (the plugin itself recommends it). "Token Based Spam Protection" is in the same box.
3. Check both emails under the form's Settings › Email Notifications. The From address noreply@jmtenterprise.net must be allowed by your SMTP plugin (FluentSMTP or WP Mail SMTP). Otherwise change it to an address your mailer can send from.
4. Put the shortcode `[fluentform id="N"]` (shown after import) or the Fluent Forms Elementor widget on the Request a Quote page, in place of the Elementor Pro form.
5. Make sure the `/request-received/` page exists.
6. Send a test request and confirm both emails arrive and the redirect works.

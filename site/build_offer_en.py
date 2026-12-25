#!/usr/bin/env python3
"""Английская версия оферты: /offer-en.html (перевод для удобства; приоритет у русской версии). Идемпотентен."""
import html as H, os, re, sys, datetime
OUT = os.environ.get("OUT", "/var/www/consulembassy")
SITE = "https://consulembassy.ru"
E = H.escape

def S(t):  # **bold** -> <strong>
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)

NB = " "
SECTIONS = [
("General provisions", [
 ("p", "This document is the **public offer** of Andrei A. Fedorov, a payer of the tax on professional income (hereinafter, the Contractor), to conclude a contract for the paid provision of information and consulting services on the terms set out below."),
 ("p", "This document is a public offer within the meaning of paragraph 2 of Article 437 of the Civil Code of the Russian Federation: it contains all the essential terms of the contract and is addressed to any legally capable individual who applies to the Contractor."),
 ("p", "The offer is published at consulembassy.ru/offer.html and applies to the services provided through the website consulembassy.ru and the Telegram bot @Consul111bot."),
 ("p", "A contract concluded by accepting this offer does not need to be signed on paper and has the force of a contract concluded in writing (paragraph 3 of Article 434 and paragraph 3 of Article 438 of the Civil Code of the Russian Federation)."),
 ("note", "Read the offer before you start filling in the questionnaire or paying for a service. If you do not agree with even one of the terms, do not perform the actions listed in section 5: in that case the contract will not be concluded."),
 ("p", "The user agreement, the personal data processing policy and the refund terms form an integral part of this offer."),
]),
("Terms and definitions", [
 ("p", "**Contractor** means Andrei A. Fedorov, a payer of the tax on professional income, whose details are given in section 3."),
 ("p", "**Customer** means a legally capable individual aged 18 or over who has accepted this offer."),
 ("p", "**Bot** means the Telegram bot @Consul111bot, through which the Customer fills in the questionnaire, pays for the service and receives the result."),
 ("p", "**Website** means the set of web pages published at consulembassy.ru."),
 ("p", "**Questionnaire** means the sequence of the Bot's questions and the Customer's answers, together with the copies of documents attached by the Customer, on the basis of which the Contractor prepares the result."),
 ("p", "**Services** means the information and consulting services on the preparation of documents and on consulting listed in section 4."),
 ("p", "**Result** means the documents, certificates or written answers prepared by the Contractor and delivered to the Customer in Telegram."),
 ("p", "**Acceptance** means the actions of the Customer named in section 5, which mean full and unconditional acceptance of the terms of the offer."),
]),
("Information about the Contractor", [
 ("raw", "<p>Andrei A. Fedorov, a payer of the tax on professional income (self-employed).<br>\nTaxpayer ID (INN): 672604772766.<br>\nAddress: Russia, Smolensk Region, Safonovo, Revolyutsionnaya Street, building&nbsp;5, apartment&nbsp;12.<br>\nPhone: <a href=\"tel:+79997122515\">+7&nbsp;999&nbsp;712-25-15</a>.<br>\nEmail: <a href=\"mailto:consul1428@ya.ru\">consul1428@ya.ru</a>.<br>\nTelegram: <a href=\"https://t.me/Consul111bot\">@Consul111bot</a>.</p>"),
 ("note", "**The Contractor is a private individual. The Contractor is not a government body and is not connected with the Ministry of Foreign Affairs of the Russian Federation, the Ministry of Internal Affairs of the Russian Federation, consular offices or any other public authority.** The Contractor does not act on their behalf, does not perform their functions and has no authority to take decisions on citizens' applications."),
]),
("Subject of the contract", [
 ("p", "The Contractor provides the Customer with information and consulting services on the preparation of documents intended for the Customer's subsequent independent submission to consular offices and other bodies, and the Customer pays for these services."),
 ("p", "List of services:"),
 ("ol", ["preparation of a visa application form;",
         "preparation of an application form for an international passport;",
         "checking whether an invitation to the Russian Federation is on record;",
         "checking the readiness of an international passport;",
         "preparation of a set of documents for consular registration;",
         "preparation of powers of attorney and consents;",
         "written review of the Customer's documents and situation (“Review of your documents for a Russian visa”);",
         "personal consultation on consular matters;",
         "provision of digital materials (route cards and checklists) on the terms of section"+NB+"16."]),
 ("p", "Answers to other questions related to the preparation of documents, and feedback on a service provided, are given free of charge."),
 ("p", "The subject of the contract is the preparation of documents and consulting. The contract is not a contract of agency, a commission agreement or a contract of representation: the Contractor does not represent the Customer's interests and does not act as an intermediary in obtaining public services."),
 ("note", "The Contractor does not submit documents on the Customer's behalf, does not book appointments, does not deal with consular offices or other bodies on the Customer's behalf, does not collect documents for the Customer and does not accompany the Customer when documents are submitted. The exception is the service “power of attorney in electronic form submitted through the website of the Ministry of Foreign Affairs of Russia”: on the Customer's instruction and on the basis of the Customer's data, the Contractor submits the electronic form of the power of attorney through the website of the Ministry of Foreign Affairs of Russia. All actions related to submitting documents and communicating with public authorities are carried out by the Customer independently and in the Customer's own name."),
 ("p", "Service languages: Russian, English, Arabic. The language is chosen by the Customer at the start of the questionnaire."),
]),
("Acceptance of the offer and conclusion of the contract", [
 ("p", "In accordance with paragraph 3 of Article 438 of the Civil Code of the Russian Federation, acceptance of the offer means the Customer performing either of the following actions:"),
 ("ol", ["starting to fill in the questionnaire in the Bot, that is, sending the Bot the first answer to a question of the chosen service;",
         "paying for the service in full or in part."]),
 ("p", "The contract is considered concluded from the moment either of these actions is performed, whichever occurs first. No separate document is drawn up on paper."),
 ("p", "By accepting, the Customer confirms that:"),
 ("ul", ["they have read the full text of the offer, understand its terms and accept them without reservation;",
         "they are 18 or over and have full legal capacity;",
         "they have read the personal data processing policy and consent to the processing of their personal data;",
         "they understand that the Contractor does not guarantee a positive decision of a public authority on their application, and that they may prepare and submit the documents on their own, without the Contractor."]),
 ("p", "The contract is concluded on the terms of the edition of the offer published on the Website at the time of acceptance."),
]),
("Procedure for providing services and deadlines", [
 ("p", "Services are provided remotely in the following order:"),
 ("ol", ["the Customer opens the Bot, chooses the service language and the service required;",
         "the Customer answers the questions of the questionnaire in turn and attaches the requested copies, scans and photographs of documents;",
         "the Bot forms the request and tells the Customer the price of the chosen service;",
         "the Customer pays for the service as described in section"+NB+"7;",
         "the Contractor prepares the result and delivers it to the Customer in Telegram."]),
 ("p", "The preparation period is **one day** from the moment the payment is received by the Contractor. The period is counted provided that the questionnaire is fully completed and the Customer has provided all necessary information and copies of documents."),
 ("p", "**Urgent rate.** At the Customer's request, the service is provided urgently: the preparation period is **five hours** from the moment the payment is received by the Contractor. The urgent rate is available from Monday to Friday, 8:00 to 22:00 Moscow time; its price is twice the price of the service. If the payment is received outside this time, the period is counted from the next opening of urgent requests (Monday to Friday, 8:00 Moscow time). The rules on suspension of the period set out in this section also apply to the urgent rate."),
 ("p", "**Personal consultation.** A consultation is held by prior arrangement: the Customer describes the question, the Contractor assesses its complexity and names the price (from RUB"+NB+"5,000 to RUB"+NB+"15,000) and the format, either a call or a written solution. Payment is made through a separate link after the Customer agrees to the terms. The period of the consultation is agreed individually; the period stated in this section does not apply to it."),
 ("p", "If the information provided is insufficient or contradictory, the Contractor requests the missing data through the Bot. The period is suspended from the moment the request is sent and resumes from the moment the Customer's full reply is received."),
 ("p", "A service is considered provided from the moment the result is delivered to the Customer in Telegram. No separate service acceptance certificate is drawn up. If within 3 calendar days of delivery of the result the Customer has not sent the Contractor reasoned comments, the service is considered accepted without comments."),
 ("p", "Errors and inaccuracies made by the Contractor when preparing the result are corrected free of charge within a reasonable time after receipt of the Customer's comments. Changes caused by the Customer providing new or corrected information are not a repeated provision of the service and are paid as a new service."),
]),
("Price of services and payment procedure", [
 ("p", "The prices of services are stated in Russian roubles and are as follows:"),
 ("ul", ["preparation of a visa application form: RUB"+NB+"900;",
         "preparation of an application form for an international passport: RUB"+NB+"900;",
         "checking whether an invitation to the Russian Federation is on record: RUB"+NB+"450;",
         "checking the readiness of an international passport: RUB"+NB+"450;",
         "consular registration: RUB"+NB+"450;",
         "power of attorney or consent, text only (the Customer completes and submits it independently): RUB"+NB+"1,500;",
         "power of attorney in electronic form submitted through the website of the Ministry of Foreign Affairs of Russia (the Contractor submits the form): RUB"+NB+"3,000;",
         "review of your documents for a Russian visa (written review of documents): RUB"+NB+"1,499;",
         "personal consultation: from RUB"+NB+"5,000 to RUB"+NB+"15,000 (the exact price is named in advance, before payment);",
         "route card (digital material): RUB"+NB+"790 per card in one language (Russian, English or Arabic, at the Customer's choice); the same card in a second language: RUB"+NB+"395, in a third language: RUB"+NB+"237 (the terms of section"+NB+"16)."]),
 ("p", "Answers to other questions and feedback on a service provided are free of charge."),
 ("note", "**Consular, government and other official fees and duties, and the cost of third-party services (translations, notarial acts, medical certificates, insurance, delivery), are not included in the Contractor's prices and are paid by the Customer independently.** The Contractor does not accept such fees and does not transfer them on the Customer's behalf."),
 ("p", "Payment is made online by bank card on a 100% prepayment basis. The Customer's payment obligation is considered fulfilled from the moment the funds are credited to the Contractor."),
 ("p", "Fees of banks and payment services, if charged to the payer, are paid by the Customer in addition and are not included in the price of the services."),
 ("p", "The prices of services are set in Russian roubles. A price shown on the Website or in the Bot in US dollars is approximate and is given for convenience: the amount charged in another currency depends on the conversion rate applied by the payer\u2019s bank."),
 ("p", "The Contractor may change the prices of services by publishing new prices on the Website and in the Bot. A price change does not apply to requests already paid for: the service is provided at the price in force at the time of payment."),
 ("note", "The Contractor applies the tax on professional income. For each payment the Contractor issues a receipt in the “Moy Nalog” app and delivers it to the Customer in the same way the work was carried out, or to the email address given by the Customer. A fiscal receipt under Federal Law No."+NB+"54-FZ is not issued: payers of the tax on professional income are exempt from using cash register equipment."),
]),
("Rights and obligations of the parties", [
 ("h3", "The Contractor must"),
 ("ul", ["provide the service in the scope and within the period set out in sections 4 and 6;",
         "prepare documents on the basis of the information provided by the Customer and taking into account the requirements known to the Contractor at the time of preparation;",
         "correct, free of charge, errors made through the Contractor's fault;",
         "keep the Customer's data confidential and process the Customer's personal data in accordance with the personal data processing policy;",
         "reply to the Customer's enquiries within a reasonable time."]),
 ("h3", "The Contractor has the right to"),
 ("ul", ["request from the Customer additional information and documents needed to provide the service;",
         "suspend the service until the requested information is received;",
         "engage third parties to provide the service, remaining responsible to the Customer for the result;",
         "withdraw from the contract with a full refund if the Customer demands that knowingly false information be entered in the documents, asks for help in circumventing established requirements or in committing other unlawful acts;",
         "withdraw from the contract with a full refund if the Customer uses insults or other unacceptable behaviour in correspondence."]),
 ("h3", "The Customer must"),
 ("ul", ["provide complete, accurate and truthful information and genuine copies of documents;",
         "reply to the Contractor's requests in good time;",
         "pay for the service in the amount and manner set out in section"+NB+"7;",
         "check the result received and report any comments within the period stated in section"+NB+"6;",
         "submit documents to public authorities independently and pay official fees independently;",
         "keep access to their Telegram account secure."]),
 ("h3", "The Customer has the right to"),
 ("ul", ["receive information on the progress of the service;",
         "ask free questions and receive feedback;",
         "withdraw from the contract in the manner set out in section"+NB+"12;",
         "at any time prepare and submit the documents independently, without the Contractor."]),
 ("note", "The Contractor does not verify the authenticity of the documents presented or the accuracy of the information provided by the Customer, and assumes that they are correct. A refusal by a public authority, the return of an application, a longer processing period and other adverse consequences caused by false, inaccurate or incomplete information from the Customer are borne by the Customer. Re-preparing documents in that case is paid as a new service."),
]),
("No guarantee of result", [
 ("note", "The Contractor does not guarantee and cannot guarantee a positive decision on the Customer's application. The decision to issue a visa, to issue an international passport, to register a person with the consulate and any other decision on an application is taken by the competent public authority independently, within its competence and at its discretion."),
 ("p", "**The Contractor does not influence and cannot influence** the decision of a public authority, the time it takes to consider an application, the appointment booking procedure or the opening hours of consular offices. The Contractor has no arrangements with employees of public authorities and does not offer services to speed up consideration or to guarantee receipt of documents."),
 ("p", "**A refusal by a public authority, suspension of consideration, a request for additional documents, or a change in the requirements for the set of documents after the result is delivered is not a defect in the service provided and is not in itself a ground for a refund,** if the Contractor prepared the documents in accordance with the information provided by the Customer."),
 ("note", "The Customer may prepare and submit the documents independently, without contacting the Contractor and without paying for the Contractor's services. Requirements for documents and the submission procedure are published by public authorities openly. Contacting the Contractor is the Customer's voluntary choice, which saves time and reduces the risk of errors in the questionnaire, but does not replace or substitute the public procedure."),
]),
("Liability of the parties", [
 ("p", "For non-performance or improper performance of obligations the parties are liable in accordance with the legislation of the Russian Federation."),
 ("p", "The Contractor compensates documented actual damage caused to the Customer through the Contractor's fault. The parties have agreed that the amount of such compensation does not exceed the price of the service paid for, except where the legislation of the Russian Federation, including the Law of the Russian Federation “On Protection of Consumer Rights”, sets a different amount of liability."),
 ("p", "**The Contractor is not liable for:**"),
 ("ul", ["decisions, actions and omissions of public authorities, consular offices and visa centres, including refusals and longer processing periods;",
         "the consequences of the Customer providing false, inaccurate or incomplete information;",
         "changes in the requirements of public authorities that occur after the result is delivered to the Customer;",
         "failures of Telegram, the Internet, payment systems and other third-party services;",
         "the Customer losing access to their Telegram account, and third parties gaining access to the correspondence through the Customer's fault;",
         "the Customer's lost profit, including travel, booking and insurance costs."]),
 ("p", "The Customer is responsible for the accuracy of the information provided and for the lawfulness of passing third parties' personal data to the Contractor."),
]),
("Force majeure", [
 ("p", "The parties are released from liability for non-performance of obligations if it is caused by force majeure, that is, extraordinary circumstances that are unavoidable in the given conditions and arose after the contract was concluded."),
 ("p", "The parties regard as such circumstances, in particular: natural disasters, fires, hostilities, terrorist acts, epidemics, strikes, acts and decisions of public authorities, including the closing of borders and the suspension of consular offices, and large-scale failures of communication networks, power supply and payment systems."),
 ("p", "The party affected by such circumstances notifies the other party within 10 calendar days of their occurrence. The time for performance of obligations is extended for the duration of the circumstances."),
 ("p", "**If force majeure lasts more than 30 calendar days, either party may withdraw from the contract.** In that case the Contractor refunds the Customer for the services that were not provided."),
]),
("Withdrawal from the contract and refund", [
 ("p", "**The Customer may withdraw from the contract at any time,** provided that the Contractor's actually incurred expenses are paid (Article 782 of the Civil Code of the Russian Federation, Article 32 of the Law of the Russian Federation “On Protection of Consumer Rights”)."),
 ("p", "If the Contractor has not yet started preparing the documents, the payment is refunded in full. If preparation has started, the amount is refunded less the expenses actually incurred, the size of which the Contractor confirms."),
 ("p", "If the service was provided with defects, the Customer may exercise the rights provided by Article 29 of the Law of the Russian Federation “On Protection of Consumer Rights”, including free elimination of the defects, a reduction in price or withdrawal from the contract with a refund."),
 ("p", "**A refund request is sent to consul1428@ya.ru or through the Bot** and is considered within 10 calendar days of receipt. The refund is made in the same way as the payment was made."),
 ("p", "The detailed refund procedure is described in the refund terms, which form an integral part of this offer."),
]),
("Personal data", [
 ("p", "**By accepting the offer, the Customer consents** to the processing of their personal data by the Contractor for the purpose of providing the services, in the scope and on the terms set by Federal Law No."+NB+"152-FZ of 27 July 2006 “On Personal Data” and the personal data processing policy."),
 ("p", "To provide the services, the following are processed, in particular: surname, first name, patronymic, sex, date and place of birth, citizenship, registration and actual residence addresses, phone number and email, internal and international passport data, scans and photographs of passport pages, a child's birth certificate, information on employment over the past 10 years, data on relatives in Russia, and the Telegram user ID and username."),
 ("p", "Processing is mixed, automated and non-automated. **The data is stored on a server located in the territory of the Russian Federation.**"),
 ("p", "By passing third parties' personal data (children, spouses, relatives) to the Contractor, the Customer confirms that they have obtained those persons' consent to such transfer and processing."),
 ("p", "**The Customer may withdraw consent to the processing of personal data** by sending a notice to the Contractor's email address. Withdrawal of consent before the result is delivered makes it impossible to provide the service and means the Customer's withdrawal from the contract under section"+NB+"12."),
]),
("Dispute resolution", [
 ("p", "**The parties resolve disputes through negotiations. The pre-trial claim procedure is mandatory.**"),
 ("p", "A claim is sent in writing to consul1428@ya.ru or through the Bot and must state the substance of the demand, the circumstances on which it is based and information that allows the request to be identified (date of contact, service, Telegram username)."),
 ("p", "**The period for considering a claim and sending a reply is 10 calendar days** from receipt."),
 ("p", "If the dispute is not settled under the claim procedure, it is referred to a court in accordance with the legislation of the Russian Federation. A Customer who is a consumer may bring a claim at their choice: at their place of residence or stay, at the place where the contract was concluded or performed, or at the Contractor's place of location (Article 17 of the Law of the Russian Federation “On Protection of Consumer Rights”)."),
 ("p", "The law of the Russian Federation applies to the relations of the parties."),
]),
("Term of the offer and its amendment", [
 ("p", "The offer takes effect from the moment it is published on the Website and remains in force indefinitely until withdrawn by the Contractor."),
 ("p", "**The Contractor may amend or withdraw the offer at any time.** Amendments take effect from the moment the new edition is published on the Website, unless another date is stated in it. Contracts concluded before the amendments take effect are governed by the edition of the offer in force at the time of acceptance."),
 ("p", "Withdrawal of the offer does not terminate the Contractor's obligations under contracts concluded before withdrawal."),
 ("p", "The Customer monitors changes to the offer independently. The current edition is always available at consulembassy.ru/offer.html; the date of the edition is stated at the beginning of the document."),
 ("p", "Exchange of messages between the parties through the Telegram Bot and at the email addresses stated in the contract is recognised as legally significant. A message is considered received on the day it is sent."),
 ("p", "If individual provisions of the offer are found invalid, this does not make the remaining provisions or the contract as a whole invalid."),
 ("p", "In everything not regulated by this offer, the parties are guided by the legislation of the Russian Federation."),
]),
("Digital materials (route cards and checklists)", [
 ("p", "**Digital materials** are information materials in electronic form (PDF files) prepared by the Contractor: **route cards**, a step-by-step description of the procedure and the list of documents for a typical situation, and **checklists**, lists for self-checking a set of documents."),
 ("p", "Route cards are provided for a fee; their price is stated in section"+NB+"7, on the Website and in the Bot. Checklists are provided free of charge on the terms of this section. For paid digital materials, acceptance of the offer is their payment."),
 ("p", "The material is delivered in electronic form, as a file or a link in Telegram or on the Website, immediately after payment (free checklists, at the Customer's request). The material is considered delivered from the moment access to it is provided. The period in section"+NB+"6 does not apply to digital materials."),
 ("p", "**Language, price and download period.** A route card is provided in one language of the Customer's choice: Russian, English or Arabic. The price is stated in Russian roubles; if the payment is made with a card of a foreign bank, the amount in the payer's currency depends on the exchange rate of the payer's bank. The download link is valid for 24 hours from the moment of payment; during this period the file may be downloaded any number of times, after which the link ceases to be valid."),
 ("p", "**Discount for other languages.** If, within 24 hours of payment for a route card, the Customer orders the same card in a second language, its price is RUB"+NB+"395 (a 50% discount); if the Customer then orders it in a third language, the price is RUB"+NB+"237 (a 70% discount). The discount applies only within this period and only to the same route card."),
 ("note", "**Digital materials are for information only.** They are prepared on the basis of legislation and practice at the date of preparation, are not an individual consultation and do not take into account the particulars of the Customer's specific situation. The Contractor does not guarantee the decision of a consular office or another public authority (section"+NB+"9). To have a specific situation reviewed, the Customer may order the service “Review of your documents for a Russian visa”."),
 ("p", "The Customer may use the material for personal purposes. Without the Contractor's written consent it is prohibited to resell the material, publish it, pass it to third parties for commercial use or distribute it for any other purpose. The exclusive rights to the materials belong to the Contractor."),
 ("p", "**Refund.** The material is delivered to the Customer in full immediately after payment, so once access has been provided the payment is not refunded, except where the file does not open or is damaged. In those cases the Contractor replaces the file free of charge within a reasonable time and, if it cannot be replaced, refunds the payment under section"+NB+"12. If payment has been received but access to the material has not been provided, the payment is refunded in full. The Customer's rights under consumer protection legislation are preserved."),
 ("p", "The provisions of sections 9, 10 and 12–15 apply to digital materials subject to this section."),
]),
]
TITLE_NOTE = ("This is a translation of the public offer, provided for convenience. The Russian version at "
              "<a href=\"/offer.html\">consulembassy.ru/offer.html</a> is the legally binding one; "
              "in case of any discrepancy the Russian version prevails.")


def render_block(b):
    k, v = b[0], b[1]
    if k == "p": return "            <p>%s</p>\n" % S(E(v, quote=False))
    if k == "note": return "            <p class=\"doc__note\">%s</p>\n" % S(E(v, quote=False))
    if k == "h3": return "            <h3>%s</h3>\n" % E(v, quote=False)
    if k == "raw": return "            %s\n" % v
    if k in ("ol", "ul"):
        return "            <%s>\n%s            </%s>\n" % (k, "".join("                <li>%s</li>\n" % S(E(x, quote=False)) for x in v), k)
    raise ValueError(k)


def build():
    src = open(OUT + "/offer.html", encoding="utf-8").read()
    css = re.search(r'href="(styles\.css[^"]*)"', src).group(1)
    ico = re.search(r'<link rel="icon"[^>]*>', src)
    ico = ico.group(0) if ico else ""
    met = re.search(r'<!-- Yandex\.Metrika counter -->.*?<!-- /Yandex\.Metrika counter -->', src, re.S)
    met = met.group(0) if met else ""
    toc = "".join('                <li><a href="#s%d">%s</a></li>\n' % (i, E(t)) for i, (t, _) in enumerate(SECTIONS, 1))
    secs = ""
    for i, (t, blocks) in enumerate(SECTIONS, 1):
        secs += '        <section id="s%d">\n            <h2>%d. %s</h2>\n%s        </section>\n' % (
            i, i, E(t), "".join(render_block(b) for b in blocks))
    return f"""<!DOCTYPE html>
<html lang="en" dir="ltr">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Public offer — Konsul-Bot</title>
    <meta name="description" content="English translation of the public offer for information and consulting services on the preparation of documents for consular offices: subject, prices, terms, refunds, disclaimers. The Russian version prevails.">
    <link rel="canonical" href="{SITE}/offer-en.html">
    <link rel="alternate" hreflang="ru" href="{SITE}/offer.html">
    <link rel="alternate" hreflang="en" href="{SITE}/offer-en.html">
    <meta name="theme-color" content="#16265a">
    {ico}
    <link rel="stylesheet" href="{css}">
{met}
</head>
<body>
    <a class="skip" href="#doc">Skip to content</a>
    <div class="shell">
    <header class="head">
        <a class="brand" href="/">
            <span>
                <span class="brand__name">Konsul-Bot</span>
                <span class="brand__tag">Help with consular documents</span>
            </span>
        </a>
        <nav class="nav" aria-label="Main menu">
            <a href="/proverka/en/">Review of your documents for a Russian visa</a>
            <a href="/checklists/en/">Free checklists</a>
            <a href="/offer.html">Русская версия</a>
        </nav>
    </header>

    <main class="doc" id="doc">
        <p class="label">Contract</p>
        <h1>Public offer</h1>
        <p class="doc__meta">Edition of 1 December 2026</p>
        <p class="doc__note">{TITLE_NOTE}</p>
        <nav class="doc__toc" aria-label="Contents">
            <ol>
{toc}            </ol>
        </nav>
{secs}    </main>
    </div>

    <footer class="foot">
        <div class="foot__bottom">
            <p class="requisites">Konsul-Bot is a private service. Self-employed Andrei A. Fedorov, INN 672604772766, Safonovo. Email consul1428@ya.ru.</p>
        </div>
    </footer>
</body>
</html>
"""


def main():
    page = build()
    open(OUT + "/offer-en.html", "w", encoding="utf-8").write(page)
    sp = OUT + "/sitemap.xml"
    if os.path.exists(sp):
        s = open(sp, encoding="utf-8").read()
        loc = SITE + "/offer-en.html"
        if "<loc>%s</loc>" % loc not in s:
            open(sp, "w", encoding="utf-8").write(s.replace("</urlset>", "  <url><loc>%s</loc><lastmod>%s</lastmod></url>\n</urlset>" % (loc, datetime.date.today().isoformat())))
    print("OFFER_EN_OK", len(page))


if __name__ == "__main__":
    main()

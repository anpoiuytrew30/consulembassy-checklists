# -*- coding: utf-8 -*-
# Английский перевод пользовательского соглашения (редакция от 30.08.2026). Приоритет у русской версии.
NAME = "terms-en"
TITLE = "User agreement"
LABEL = "Service rules"
META = "Edition of 30 August 2026"
DESC = "English translation of the user agreement of the Konsul-Bot service: what the website and the bot do, the rights and duties of the user, limits of liability."
SECTIONS = [
("Terms and definitions", [
 ("p", "In this agreement the words below have the following meanings."),
 ("p", "**Contractor** means Andrei A. Fedorov, a payer of the tax on professional income (self-employed), taxpayer ID (INN) 672604772766."),
 ("p", "**Website** means the website at consulembassy.ru with all its pages and sections."),
 ("p", "**Bot** means the Konsul-Bot program available in the Telegram messenger at t.me/Consul111bot."),
 ("p", "**Service** means the Website and the Bot together, as a single way of contacting the Contractor."),
 ("p", "**User** means anyone who has opened the Website or started the Bot, whether or not they have ordered anything."),
 ("p", "**Customer** means a User who has chosen a paid service, accepted the offer and paid for it. A Customer remains a User, and this agreement continues to apply to them."),
 ("p", "**Request** means a questionnaire that is being filled in, or has been filled in, in the Bot, together with the attached files. An unfinished Request is called a draft."),
 ("p", "**Offer** means the public contract for paid services published on the page offer.html."),
]),
("Subject of the agreement and how it is accepted", [
 ("p", "The agreement sets out the rules for using the Website and the Bot: what the Service does and does not do, what the User may and must do, and within what limits the Contractor is liable. The agreement does not set out the parties' payment obligations — those are governed by the Offer."),
 ("p", "The agreement is an offer from the Contractor addressed to all Users. It is considered accepted from the moment the User starts using the Service: opens any page of the Website or sends the Bot a first message or command. Such actions are recognised as acceptance under paragraph 3 of Article 438 of the Civil Code of the Russian Federation. No separate signature or exchange of paper documents is required."),
 ("p", "If you do not agree with even one of the terms of the agreement, do not use the Website or the Bot. Continued use means that the terms are accepted in full and without reservations."),
]),
("Status of the Contractor and limits of the Service", [
 ("p", "The Contractor is a private individual, a payer of the tax on professional income. The Service is not a government body and is not connected with the Ministry of Foreign Affairs of Russia, the Ministry of Internal Affairs of Russia, consular offices or any other government bodies and the organisations under them. The Website and the Bot are not an official website or an official channel of communication of any government body."),
 ("p", "The Service provides information and consulting services: it helps you understand the requirements for documents and prepare their text in a form suitable for submission. The Contractor does not represent the User before government bodies, does not act as an intermediary in obtaining government services, does not submit documents on the User's behalf and does not take part in the examination of applications."),
 ("p", "The Contractor does not guarantee a result. The decision on an application is made by the consular office under its own rules. The Contractor cannot influence that decision, speed it up or predict it, and does not promise to. A refusal by a consulate, a request for additional documents, or a change in the rules of acceptance or in the processing times is not a defect in the Contractor's services."),
 ("p", "The User may prepare and submit the documents independently, without contacting the Contractor and without any intermediaries. Using the Service is a voluntary choice, not a condition of submitting documents. Consular offices publish the application forms and the requirements for them openly."),
 ("p", "Consular, government and other official fees are not included in the price of the services and are paid by the User independently and directly to the relevant body."),
]),
("How to use the Bot", [
 ("p", "Working with the Bot is arranged in the same way for all services and consists of several steps."),
 ("ol", ["The User opens the Bot in Telegram and sends the /start command.",
         "The User chooses the language of service: Russian, English or Arabic.",
         "In the main menu the User chooses the service they need or one of the free sections — prices, “Other question”, “Feedback”.",
         "Before a paid service the Bot shows the Offer. Work on the questionnaire begins only after the User has pressed the consent button. If consent is not given, the Bot returns the User to the menu and collects no data.",
         "The User answers the questions of the questionnaire one at a time. The “Back” button lets the User return to the previous question and correct an answer.",
         "After the last question the Request is given a number and passed to the Contractor, and the Bot states the amount to be paid.",
         "The finished documents are delivered in the same Telegram chat."]),
 ("p", "The Bot understands the commands: /start — start again and open the menu, /help — brief help, /status — the state of the current Request, /cancel — cancel."),
 ("p", "The /cancel command stops the filling in of the questionnaire and deletes the unfinished Request: the answers entered and the files uploaded for the draft are erased without the possibility of recovery. Filling in can be cancelled at any step before it is completed. If the questionnaire has already been completed and passed to the Contractor, /cancel does not apply to it — for such a Request, write to the email address given in section 12."),
 ("p", "The free sections — answers to other questions and feedback — are available without accepting the Offer and without payment."),
]),
("Paid services and the Offer", [
 ("p", "Five paid services can be ordered through the Bot: preparation of a visa application form — RUB 900, preparation of an international passport application form — RUB 900, checking whether an invitation to the Russian Federation is on record — RUB 450, checking the readiness of an international passport — RUB 450, and preparation of documents for consular registration — RUB 450. The preparation time is one day from payment; the result is delivered in Telegram."),
 ("p", "The terms of payment, the content of the result, the parties' rights in the event of defects in the work and the procedure for terminating the contract are set out in the Offer, and the grounds and procedure for refunds are set out in the refund terms. In case of a discrepancy between this agreement and the Offer regarding a paid service, the terms of the Offer apply."),
]),
("Duties of the User and accuracy of information", [
 ("p", "The quality of the result depends directly on what the User tells the Bot, so the User must provide complete, accurate and up-to-date information and upload legible images of documents. The Contractor assumes that the data received is accurate and is not obliged to check it against third-party sources."),
 ("p", "The consequences of inaccurate, incomplete or outdated information are borne by the User. A mistake in the spelling of a name, a passport number, dates or addresses made by the User when filling in the questionnaire is not a defect in the Contractor's service."),
 ("p", "If the User provides information about other people — family members, children, relatives in Russia, employers — the User confirms that they have the legal right to do so: they have obtained the consent of those people or act as their legal representative. The User bears responsibility to third parties for passing on their data."),
 ("p", "It is forbidden to upload to the Bot the documents of other people without a legal basis. The User may submit documents that belong to the User or to a person whose legal representative the User is."),
 ("p", "The User must also: keep access to their Telegram account secure; check the documents received from the Contractor before submitting them to a consular office; not impersonate another person. A person who has reached the age of eighteen may use the Service independently; for a minor, their legal representative acts."),
]),
("Prohibited actions", [
 ("p", "When using the Service it is prohibited to:"),
 ("ul", ["interfere with the operation of the Website and the Bot, disrupt their performance, create excessive load or spread malicious code;",
         "try to gain access to restricted sections, the server, databases or the Requests of other users, or circumvent technical restrictions;",
         "collect data automatically: parsing, scraping, mass sending of requests to the Website or the Bot, or the use of robot programs and other means of automatic interaction without the Contractor's written permission;",
         "use the Service for unlawful purposes, including the preparation of knowingly false information, misleading consular or other bodies, or forging documents;",
         "impersonate the Contractor, their employee or a representative of a government body, or create copies of the Website and the Bot that could mislead other people;",
         "post in messages to the Bot insults, threats or other material prohibited by the legislation of the Russian Federation."]),
 ("p", "If these rules are broken, the Contractor may stop serving the User and refuse to accept further Requests without prior notice. Settlements for services already paid for are in this case made under the rules of the Offer and the refund terms."),
]),
("Personal data", [
 ("p", "To prepare documents the Bot collects personal data: surname, first name and patronymic, sex, date and place of birth, citizenship, addresses, telephone and email, the data of the internal and international passports and their scans, information about employment, data about relatives, and the Telegram user ID and username."),
 ("p", "Processing is carried out in accordance with Federal Law No. 152-FZ of 27 July 2006 “On Personal Data”; the data is stored on a server in the territory of the Russian Federation, and the processing is mixed — automated and non-automated. The full list of data, the purposes, the storage periods, the procedure for withdrawing consent and the rights of the data subject are described in the personal data processing document."),
]),
("Intellectual property", [
 ("p", "The texts of the Website, its structure and design, images, the program code of the Website, as well as the texts of the Bot's messages, the wording of its questions and the logic of its questionnaires are results of intellectual activity. The exclusive rights to them belong to the Contractor or are used by the Contractor on a lawful basis."),
 ("p", "The User is permitted to view the content of the Website and the Bot, and to save and print it for personal non-commercial use. Copying, reproduction, adaptation and publication of the materials, including for creating a similar service, without the Contractor's written permission are not allowed. Quotation for informational purposes is allowed to the extent justified by the purpose of the quotation, with the source indicated and an active link to consulembassy.ru."),
 ("p", "The rights to the materials that the User uploads to the Bot remain with the User. The Contractor uses them solely to prepare documents for the Request. Documents prepared for the Customer are handed over to the Customer and used by them freely."),
]),
("The Service is provided “as is”", [
 ("p", "The Website and the Bot are provided on an “as is” basis. The Contractor does not guarantee uninterrupted or error-free operation of the Service, its availability at any given moment or its compatibility with any device or program. Technical interruptions for maintenance, updates and repairs are possible."),
 ("p", "The Bot works inside the Telegram messenger, which is owned and managed by a third party. The availability of Telegram, the safety of correspondence in it, the speed of message delivery, and the operation of communication networks, internet providers and payment services do not depend on the Contractor. Their failures, restrictions and blocking are not a breach by the Contractor, but the time for providing a paid service is extended by the length of such an interruption."),
 ("p", "The reference materials on the Website and in the Bot are informational, are not legal advice and do not replace official clarifications. The requirements of consular offices for documents change — current requirements should be checked on the official resources of the relevant office. The Website may contain links to third-party resources; the Contractor is not responsible for their content or for the consequences of following them."),
]),
("Limitation of liability", [
 ("p", "The Contractor is responsible for what is within their power: for the quality of the preparation of documents and for the safety of the data received. The Contractor is not liable for the decision of a consular or other government body, for the time taken to examine an application, for a refusal to accept documents, or for a change in official requirements after the result has been delivered."),
 ("p", "The Contractor is not liable for the consequences of inaccurate information provided by the User, for the actions of third parties, for lost profit, or for indirect losses: the cost of air tickets and bookings, consular fees, travel expenses and other related costs."),
 ("p", "To the extent permitted by law, the Contractor's total liability for a particular Request is limited to the cost of the service paid for under it."),
 ("p", "This limitation does not affect the rights granted to the User as a consumer by Law of the Russian Federation No. 2300-1 of 7 February 1992 “On Protection of Consumer Rights”, and does not apply where the law does not permit liability to be limited."),
]),
("Contacting the Contractor and response times", [
 ("p", "You can write to the Contractor in two ways: through the “Feedback” section in the Bot or by email to consul1428@ya.ru. The postal address for correspondence is given in the details at the bottom of the page."),
 ("p", "An ordinary enquiry is considered within 3 working days, and a written claim within 10 calendar days of receipt. For the reply to address the substance, state the Request number, your Telegram username and the essence of the question."),
 ("p", "Messages sent from the Telegram account from which the Request was made, or from the email address given in the questionnaire, are considered to come from the User. The Contractor's replies sent in the same way are considered received by the User."),
]),
("Changes to the agreement", [
 ("p", "The Contractor may change this agreement unilaterally. The new edition is published on this page and takes effect from the moment of publication, unless the edition itself states a later date. The date of the current edition is shown under the heading of the page; no separate personal notification is sent."),
 ("p", "Continued use of the Website or the Bot after publication of a new edition means agreement with it. A Request that has already been submitted is governed by the edition in force when it was submitted. The User is advised to view this page before each new Request."),
]),
("Governing law and resolution of disputes", [
 ("p", "The law of the Russian Federation applies to the agreement and to the relations of the parties, regardless of where the User is located."),
 ("p", "The parties seek to resolve disputed questions by correspondence: the User sends an enquiry or claim in the ways set out in section 12, and the Contractor replies within the time stated there. Pre-trial correspondence does not deprive the User of the right to go to court immediately."),
 ("p", "If agreement cannot be reached, the dispute is considered by a court under the rules of the procedural legislation of the Russian Federation. A User who is a consumer may bring a claim at their choice — at the place of their residence or stay, at the place where the Contractor is located, or at the place where the contract was concluded or is performed (Article 17 of the Law of the Russian Federation “On Protection of Consumer Rights”)."),
 ("p", "If any provision of the agreement is found to be invalid, the remaining provisions continue to apply."),
]),
]

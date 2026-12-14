# ATTORNEY EVIDENTIARY ASSESSMENT  
## PROPOSED EB-1A PETITION FOR TOMAS BERGQVIST

A complete supporting statement asserting that Tomas Bergqvist presently satisfies at least three criteria under 8 C.F.R. § 204.5(h)(3) cannot responsibly be prepared from the supplied record without making material factual or legal assertions that the exhibits do not support.

The record contains substantial evidence concerning Ferrymark and may support two regulatory criteria: **original contributions of major significance** and **a leading or critical role for the distinguished Ferrymark project**. It does not, however, presently establish a third criterion by a preponderance of the evidence. Several documents also contain material inconsistencies that must be corrected before filing.

Accordingly, counsel should not submit the requested 15–25-page approval brief in its present form. Doing so would require counsel to characterize a pending patent application as an issued patent, a lightning talk as a keynote, an internal hackathon prize as a nationally or internationally recognized award, and unverified paid promotional content as qualifying independent media coverage. Each characterization would be contradicted by the underlying exhibits.

The following assessment explains the deficiencies and identifies the evidence needed to convert the case into a potentially viable EB-1A petition.

---

## I. GOVERNING LEGAL STANDARD

Section 203(b)(1)(A) of the Immigration and Nationality Act provides immigrant classification for an individual who:

1. has extraordinary ability in the sciences, arts, education, business, or athletics;
2. has demonstrated sustained national or international acclaim and whose achievements have been recognized in the field;
3. seeks to enter the United States to continue work in the area of extraordinary ability; and
4. will substantially benefit prospectively the United States.

Under 8 C.F.R. § 204.5(h)(2), extraordinary ability means “a level of expertise indicating that the individual is one of that small percentage who have risen to the very top of the field of endeavor.”

Absent a one-time achievement such as a Nobel Prize, the petition must contain evidence satisfying at least three of the ten criteria under 8 C.F.R. § 204.5(h)(3). USCIS then applies the two-step analysis discussed in *Kazarian v. USCIS*, 596 F.3d 1115 (9th Cir. 2010):

1. **Step One:** Determine whether the evidence meets the plain language of at least three regulatory criteria.
2. **Step Two:** Determine whether the evidence, considered in the aggregate, demonstrates sustained national or international acclaim and shows that the beneficiary is among the small percentage at the very top of the field.

The applicable evidentiary standard is the preponderance of the evidence. A petitioner must establish that the claimed fact is more likely than not true. See *Matter of Chawathe*, 25 I. & N. Dec. 369, 375–76 (AAO 2010). The standard does not permit material gaps to be filled through speculation, nor does it permit promotional descriptions to supersede contradictory primary evidence.

---

## II. REGULATORY CRITERIA SUPPORTED BY THE CURRENT RECORD

### A. Original Contributions of Major Significance

The relevant criterion requires:

> “Evidence of the alien’s original scientific, scholarly, artistic, athletic, or business-related contributions of major significance in the field.”  
> 8 C.F.R. § 204.5(h)(3)(v).

The present record contains a potentially strong argument under this criterion.

The Beneficiary created Ferrymark, an open-source distributed job scheduler designed to address scheduling across heterogeneous computing fleets (Exhibits B, C, and I). The repository was created in June 2020 and, as of May 18, 2026, had accumulated 4,231 GitHub stars, 388 forks, 94 all-time contributors, 3,847 commits, 41 releases, and 2.1 million package downloads during the preceding twelve months (Exhibit I). The Beneficiary authored 1,912 commits, representing 49.7 percent of the repository’s total commits, and has cut every release tag since version 0.1 (Exhibit I).

Ferrymark’s principal technical innovation is its heterogeneity-aware placement model. Rather than treating hardware differences as a secondary configuration issue, the system jointly weighs node class, spot-eviction probability, and task shape when making placement decisions (Exhibits C and I). Ferrymark later incorporated adaptive backpressure, stability guarantees, a formal application programming interface, and multi-tenant isolation (Exhibit I).

The evidence also demonstrates practical use outside the Beneficiary’s own employment. Ironwood Freight has used Ferrymark in production since early 2023 to schedule approximately 400,000 route-optimization jobs per day across roughly 1,200 mixed-class nodes (Exhibit J). Ironwood evaluated four options and selected Ferrymark because its placement model handled the company’s heterogeneous hardware and spot capacity natively (Exhibit J). The Ironwood representative further confirmed that the company has no commercial relationship with the Beneficiary and did not pay him for Ferrymark (Exhibit J).

Bellhaven Analytics adopted Ferrymark in the third quarter of 2023 and uses it to schedule approximately 90,000 jobs per day (Exhibit J). Two Bellhaven engineers have contributed patches upstream, and one presented a talk concerning the company’s Ferrymark deployment (Exhibit J). Quietwater Media has used Ferrymark since late 2024 to schedule approximately 8,000 daily jobs in its video-transcoding tier (Exhibit J).

These independently confirmed deployments amount collectively to approximately 498,000 daily production jobs (Exhibit J). They are especially probative because the adopting companies use Ferrymark for real operational workloads rather than merely testing, downloading, or expressing interest in the project (Exhibit J).

Ferrymark’s influence also extends to other open-source systems. The Tinderbox workflow engine states that its placement system follows the approach described in Ferrymark’s design notes; the Halyard batch runner identifies Ferrymark as prior art in its scheduling request for comments; and the Cormorant machine-learning training orchestrator vendors a modified Ferrymark placement module (Exhibit I). Ferrymark has also been the subject of presentations delivered by engineers other than the Beneficiary at the Nordic Infra Summit in 2024 and DistSysDays in 2025 (Exhibit I). Third parties’ decisions to adopt, discuss, modify, and teach Ferrymark’s approach are significant because they demonstrate influence beyond the Beneficiary’s own claims.

The project’s unpaid, open-source nature does not disqualify it. Section 204.5(h)(3)(v) does not require that a contribution be commercialized or personally monetized. The relevant questions are whether the contribution was original and whether it had major significance in the field. Production adoption, downstream technical reliance, independent presentations, substantial package downloads, and a sustained contributor community can establish significance even where the creator does not charge a licensing fee.

This evidence is materially stronger than the pending patent application. The patent documentation shows only that the United States Patent and Trademark Office received a nonprovisional application naming the Beneficiary as the first inventor and Halcyon Grid as assignee (Exhibit F). The application remains pending, claims 1–7 were rejected over prior art, counsel filed a response, and the eventual scope of any issued claims remains uncertain (Exhibit F). The petition therefore must not state that the Beneficiary “holds a patent.” At most, the application may corroborate his involvement in technical development, but it should not serve as the principal basis for the original-contributions criterion.

Subject to proper authentication of the repository records, design documents, downstream references, and adopter letters, the current evidence provides a reasonable basis to contend that the Beneficiary made an original contribution of major significance through Ferrymark.

### B. Leading or Critical Role for a Distinguished Organization or Establishment

The relevant criterion requires:

> “Evidence that the alien has performed in a leading or critical role for organizations or establishments that have a distinguished reputation.”  
> 8 C.F.R. § 204.5(h)(3)(viii).

The strongest available argument concerns the Beneficiary’s role in Ferrymark, not his employment at Halcyon Grid.

Ferrymark has a structured open-source organization consisting of 94 all-time contributors and four maintainers with merge rights (Exhibit I). The Beneficiary is the repository’s sole owner, is expressly identified as project lead, authored almost half of the project’s commits, and cut every release tag since version 0.1 (Exhibit I). Those facts demonstrate that his role is both leading and critical. As sole repository owner and project lead, he occupies the project’s highest formal governance position (Exhibit I). His authorship of 1,912 of the project’s 3,847 commits further demonstrates that his role is substantive rather than honorary (Exhibit I).

The project’s reputation may be demonstrated through objective evidence. Ferrymark has received 4,231 stars and 388 forks, attracted 94 contributors, issued 41 releases, and generated 2.1 million package downloads in the most recent twelve-month period documented in the record (Exhibit I). It supports substantial production workloads at Ironwood Freight, Bellhaven Analytics, and Quietwater Media (Exhibit J). Its design has been referenced or incorporated by Tinderbox, Halyard, and Cormorant, and third-party engineers have presented talks about Ferrymark deployments and technology (Exhibit I).

These facts can support an argument that Ferrymark is a distinguished open-source technical establishment. The regulation does not restrict “organizations or establishments” to incorporated employers. Nevertheless, USCIS treatment of open-source projects under this criterion can vary, and the petition should include additional evidence that Ferrymark operates as a recognizable technical organization rather than merely as the Beneficiary’s personal software repository.

The present record does not provide a reliable basis for claiming this criterion through Halcyon Grid. The case notes and curriculum vitae state that the Beneficiary has worked at Halcyon Grid since 2019 and is currently Director of Engineering (Exhibits A and B). His personal statement similarly asserts that he leads more than fifty people and directs a platform processing several billion task executions annually (Exhibit C). The primary employment documents, however, state that Halcyon Grid offered him a Senior Software Engineer position beginning November 15, 2021, and promoted him only to Staff Engineer effective May 1, 2024 (Exhibit D). The present record contains no promotion notice appointing him Director of Engineering, no organizational chart, and no executive letter explaining the discrepancy.

Nor does the record establish Halcyon Grid’s distinguished reputation. There is no evidence concerning its revenue, market position, funding, customers, awards, press coverage, rankings, workforce, or industry standing. The recommendation letters from Halcyon employees praise the Beneficiary but do not provide objective information demonstrating that the company itself has a distinguished reputation (Exhibits K and L).

Accordingly, counsel could argue this criterion based on Ferrymark, provided the project’s organizational structure and distinguished reputation are documented more fully. Counsel should not presently rely on the claimed Director of Engineering role at Halcyon Grid.

---

## III. THE CURRENT RECORD DOES NOT ESTABLISH A THIRD CRITERION

### A. Awards and Prizes

The awards criterion requires:

> “Documentation of the alien’s receipt of lesser nationally or internationally recognized prizes or awards for excellence in the field of endeavor.”  
> 8 C.F.R. § 204.5(h)(3)(i).

The Halcyon Grid Innovation Award does not meet this standard. It was an internal Hack Week prize awarded to a four-person team after fourteen teams presented prototypes and the company’s employees voted (Exhibit E). The award was not conferred by a national or international professional body, and the record contains no evidence that it is recognized outside Halcyon Grid (Exhibit E).

The award may be mentioned as internal recognition, but it cannot responsibly be characterized as a nationally or internationally recognized prize for excellence. Its title alone does not establish the required scope or reputation.

### B. Membership in Associations

The membership criterion requires:

> “Documentation of the alien’s membership in associations in the field for which classification is sought, which require outstanding achievements of their members, as judged by recognized national or international experts in their disciplines or fields.”  
> 8 C.F.R. § 204.5(h)(3)(ii).

No professional membership evidence has been supplied (Exhibit A). This criterion cannot be claimed.

### C. Published Material About the Beneficiary

The published-material criterion requires:

> “Published material about the alien in professional or major trade publications or other major media, relating to the alien’s work in the field for which classification is sought. Such evidence shall include the title, date, and author of the material, and any necessary translation.”  
> 8 C.F.R. § 204.5(h)(3)(iii).

Neither supplied press item establishes this criterion.

The TechFront Innovators article is about the Beneficiary, but it was a paid placement purchased by him for $2,400 (Exhibit H). The publication expressly disclaims independent verification and states that its content was prepared in collaboration with the featured person or the person’s representatives (Exhibit H). The supplied evidence also contains no circulation data, readership statistics, independent reputation evidence, or other documentation showing that TechFront Innovators is a professional publication, major trade publication, or other major medium (Exhibit H). No author is identified in the exhibit, even though the regulation expressly requires the author of the material.

The Infrastructure Weekly item is independent and the newsletter reportedly has approximately 24,000 subscribers, but the item is a 110-word description of Ferrymark among eleven tools covered in the issue (Exhibit H). The text supplied in the record does not identify the Beneficiary by name and therefore is not clearly “published material about the alien” within the criterion’s plain language (Exhibit H). No author is identified for that item either (Exhibit H).

The newsletter item is useful corroborating evidence concerning Ferrymark’s industry visibility and may contribute to the final-merits analysis. It does not, on the current record, satisfy every element of 8 C.F.R. § 204.5(h)(3)(iii).

### D. Judging the Work of Others

The judging criterion requires:

> “Evidence of the alien’s participation, either individually or on a panel, as a judge of the work of others in the same or an allied field of specialization for which classification is sought.”  
> 8 C.F.R. § 204.5(h)(3)(iv).

No evidence shows that the Beneficiary served as a conference reviewer, journal referee, competition judge, grant reviewer, hiring-panel evaluator, or other qualifying judge of the work of others. Maintaining an open-source repository and reviewing proposed code could potentially support this criterion if documented appropriately, but the current exhibits do not identify specific pull-request reviews, formal selection authority, review standards, or instances in which the Beneficiary judged others’ work.

This criterion cannot presently be claimed.

### E. Authorship of Scholarly Articles

The scholarly-authorship criterion requires:

> “Evidence of the alien’s authorship of scholarly articles in the field, in professional or major trade publications or other major media.”  
> 8 C.F.R. § 204.5(h)(3)(vi).

The record indicates that other projects have referred to Ferrymark’s “design notes,” but it does not provide the notes, identify their authorship, establish their scholarly character, or show that they were published in a qualifying professional or major trade publication (Exhibit I). Software code, release notes, and ordinary project documentation do not automatically constitute scholarly articles.

The DistSysDays presentation also does not satisfy this criterion. The evidence shows that the Beneficiary delivered a fifteen-minute lightning talk, not a scholarly publication (Exhibit G).

### F. Artistic Exhibitions or Showcases

The artistic-exhibitions criterion requires:

> “Evidence of the display of the alien’s work in the field at artistic exhibitions or showcases.”  
> 8 C.F.R. § 204.5(h)(3)(vii).

The Beneficiary works in distributed computing and open-source software, not an artistic field (Exhibits B and C). The supplied speaking engagement was a technical lightning talk and not an artistic exhibition or showcase (Exhibit G). This criterion is inapplicable.

### G. High Salary or Other Significantly High Remuneration

The remuneration criterion requires:

> “Evidence that the alien has commanded a high salary or other significantly high remuneration for services, in relation to others in the field.”  
> 8 C.F.R. § 204.5(h)(3)(ix).

The employment evidence shows an offered annual base salary of $178,000 in 2021 and an increase to $211,000 upon promotion to Staff Engineer in 2024 (Exhibit D). It also identifies an award of 24,000 stock options, but the record does not establish the options’ exercise price, fair-market value, vesting status, or realized value (Exhibit D).

No wage survey, compensation study, percentile data, geographic adjustment, occupation-specific benchmark, tax record, payroll statement, or current compensation verification has been supplied. A salary figure is not sufficient by itself; the regulation expressly requires a comparison to others in the field.

This criterion may become viable if reliable compensation evidence demonstrates that $211,000, together with properly valued equity or other remuneration, places the Beneficiary significantly above similarly situated distributed-systems engineers. On the present record, it cannot be claimed.

### H. Commercial Success in the Performing Arts

The commercial-success criterion requires:

> “Evidence of commercial successes in the performing arts, as shown by box office receipts or record, cassette, compact disk, or video sales.”  
> 8 C.F.R. § 204.5(h)(3)(x).

This criterion is inapplicable.

---

## IV. MATERIAL RECORD INCONSISTENCIES REQUIRING CORRECTION

### A. Employment History and Current Title

The curriculum vitae states that the Beneficiary has served as Director of Engineering at Halcyon Grid from 2019 to the present (Exhibit B). The case notes repeat that assertion (Exhibit A). The Beneficiary’s personal statement says that he leads an engineering organization of more than fifty people (Exhibit C).

The contemporaneous employment documents instead show that he received an offer to begin as Senior Software Engineer in November 2021 and was promoted to Staff Engineer in May 2024 (Exhibit D). The supplied record therefore contains an unexplained discrepancy concerning both his start date and his current position.

Before filing, Halcyon Grid should provide:

1. a complete employment-verification letter stating every title and effective date;
2. all promotion notices after May 2024;
3. a current organizational chart;
4. a description of the Beneficiary’s reporting line and direct and indirect reports;
5. evidence explaining how a Staff Engineer position became a Director of Engineering position; and
6. payroll or human-resources records confirming the current title.

Unless this discrepancy is resolved, the petition should not claim that the Beneficiary is Director of Engineering or has held that position since 2019.

### B. Patent Status

The curriculum vitae lists a “Patent,” and the personal statement says that the Beneficiary “hold[s] a patent” (Exhibits B and C). The USPTO documentation shows only a pending application (Exhibit F). The claims have faced prior-art rejections, the application remains under examination, Halcyon Grid is the assignee, and counsel has cautioned that the claims may be narrowed if a patent issues (Exhibit F).

Every reference must therefore be revised to “pending U.S. patent application.” Counsel should not state or imply that a patent has issued.

### C. DistSysDays Presentation

The curriculum vitae characterizes the Beneficiary as a “Keynote speaker” at DistSysDays 2024, and his personal statement similarly says that he was invited to keynote the event (Exhibits B and C). The official agenda identifies his presentation as a fifteen-minute lightning talk (Exhibit G). Another speaker delivered both the opening and closing keynotes (Exhibit G). The event accepted nine of eleven lightning-talk submissions and had approximately 95 attendees (Exhibit G).

The petition must describe the appearance accurately as a lightning talk. It should not call the Beneficiary a keynote speaker.

### D. Internal Innovation Award

The curriculum vitae describes the recognition as an “Innovation Award, Halcyon Grid, 2023” without explaining that it was a team award from an internal Hack Week (Exhibits B and E). Any reference should disclose that the award was voted on by company employees, was shared by a four-person team, and arose from an internal event (Exhibit E).

### E. Paid Promotional Profile

The TechFront article states that the Beneficiary is a visionary, possesses a patent, and leads an organization of more than fifty people (Exhibit H). The record shows that the Beneficiary purchased the feature for $2,400, that its content was created collaboratively, and that the publication did not independently verify its claims (Exhibit H). At least one central claim—the assertion that he has a patent—is contradicted by the patent documentation (Exhibits F and H).

If included at all, the article and invoice must be submitted together. Presenting the article without disclosing its paid nature would create a misleading record.

### F. Recommendation Letters

Both recommendation letters were written by Halcyon Grid personnel and contain nearly identical language, structure, and conclusions (Exhibits K and L). Both describe the Beneficiary as a “once-in-a-generation systems thinker,” state that Ferrymark is indispensable to organizations around the world, and place him in the “top fraction of one percent” of distributed-systems engineers (Exhibits K and L). Neither letter identifies concrete comparative criteria supporting that percentile assessment, and neither author provides a detailed account of the author’s own credentials, independent expertise, or specific firsthand observations (Exhibits K and L).

The letters may receive limited evidentiary weight because they are highly similar and come from interested colleagues at the same employer. Independent letters from actual adopters, maintainers of downstream projects, recognized distributed-systems experts, and conference organizers would be substantially more persuasive.

---

## V. EVIDENCE NEEDED BEFORE AN EB-1A PETITION SHOULD BE FILED

The most efficient strategy is to preserve the two potentially viable criteria and develop at least one additional criterion.

### A. Strengthen Original Contributions

Counsel should obtain:

1. authenticated GitHub analytics and repository-history records;
2. download statistics from the relevant package registry;
3. copies of the Tinderbox, Halyard, and Cormorant design documents;
4. evidence identifying the authors and maintainers of those downstream projects;
5. detailed letters from Ironwood Freight, Bellhaven Analytics, and Quietwater Media explaining why Ferrymark materially improved their operations;
6. letters from additional adopters among the six companies contacted by the Beneficiary;
7. objective data concerning reliability, cost savings, throughput, utilization, or other operational improvements attributable to Ferrymark;
8. evidence of adoption in different countries, if such evidence exists;
9. independent technical commentary discussing the originality of Ferrymark’s placement model; and
10. version-control evidence tying the Beneficiary personally to the project’s central innovations.

### B. Strengthen the Leading or Critical Role Criterion

For Ferrymark, counsel should obtain:

1. the complete `MAINTAINERS.md` and governance documents;
2. evidence of the Beneficiary’s release and merger authority;
3. representative records showing his review and approval of others’ contributions;
4. statements from the other maintainers explaining why his role is indispensable;
5. evidence of the project’s reputation relative to comparable schedulers; and
6. independent evidence concerning usage, downloads, contributors, integrations, and industry recognition.

For Halcyon Grid, counsel should obtain:

1. corrected employment records;
2. an organizational chart;
3. specific evidence of the Beneficiary’s decision-making authority;
4. evidence of the consequences of his work for core company operations; and
5. independent evidence establishing Halcyon Grid’s distinguished reputation.

### C. Develop the Judging Criterion

The Beneficiary’s role as project lead may generate qualifying evidence if he regularly evaluates code, architecture proposals, or technical work submitted by other engineers. Counsel should collect:

1. specific pull requests reviewed and approved or rejected by the Beneficiary;
2. repository rules showing that his review constitutes substantive peer evaluation;
3. examples of architecture proposals he evaluated;
4. evidence that contributors are professionals in the same or an allied field;
5. documentation of any conference program committee, hackathon, journal, competition, or grant-review service; and
6. invitations and completed-review confirmations.

Merely holding merge rights is not enough. The record should show actual participation in judging others’ work.

### D. Develop the High-Remuneration Criterion

Counsel should obtain:

1. current salary verification;
2. Forms W-2, pay statements, and tax records;
3. equity valuation and evidence of realized or realizable value;
4. reliable compensation surveys for comparable engineering positions;
5. percentile data adjusted for occupation, experience, seniority, and geographic market; and
6. evidence that total compensation is significantly high in relation to peers.

If the Beneficiary is in fact a Director of Engineering, the comparison should be to comparable engineering directors. If he remains a Staff Engineer, the comparison should be to comparable staff-level distributed-systems engineers.

### E. Develop Qualifying Independent Media Coverage

Counsel should seek or document genuinely independent coverage that:

1. names the Beneficiary;
2. focuses substantially on him or his work;
3. identifies the article’s title, date, and author;
4. appears in a professional publication, major trade publication, or other major medium; and
5. is accompanied by objective evidence of the publication’s circulation, audience, reputation, and industry reach.

Counsel should not arrange additional paid profiles and present them as independent acclaim.

---

## VI. PRELIMINARY FINAL-MERITS ASSESSMENT

Even if USCIS accepted original contributions and a leading or critical role, the final-merits record remains incomplete.

The strongest evidence is Ferrymark’s sustained technical development from 2020 through 2026, substantial repository activity, 2.1 million recent package downloads, a 94-person contributor base, production adoption by three identified companies, and downstream reliance by other projects (Exhibits I and J). Those facts indicate that the Beneficiary created a technically significant open-source project with real-world influence.

Nevertheless, the present evidence does not yet demonstrate sustained national or international acclaim as clearly as would be advisable for an EB-1A filing. The record contains no established national or international award, qualifying professional membership, judging record, scholarly publication record, reliable high-salary comparison, or clearly qualifying independent profile in major media (Exhibits A–J). The only documented speaking engagement was a fifteen-minute community lightning talk selected from a pool in which nine of eleven submissions were accepted (Exhibit G). The recommendation letters are internal, highly similar, and largely conclusory (Exhibits K and L).

Ferrymark may ultimately form the basis of a compelling final-merits case. Its objective adoption and downstream influence are more probative than the promotional adjectives appearing in the paid article and recommendation letters (Exhibits H–L). But the petition needs broader independent recognition and a defensible third criterion before counsel can persuasively argue that the Beneficiary belongs to the small percentage at the very top of distributed-systems engineering.

The Beneficiary’s intention to continue working in the United States is supported by his current employment and his stated plan to continue distributed-systems and open-source work in this country (Exhibits A, C, and D). That prospective-work element, however, does not cure the failure to establish three initial criteria or sustained acclaim.

---

## VII. CONCLUSION AND FILING RECOMMENDATION

The current record contains credible and potentially persuasive evidence that the Beneficiary created and leads Ferrymark, an open-source distributed scheduler with substantial usage, an active contributor community, documented production deployments, and downstream technical influence (Exhibits I and J). This evidence may support:

1. **Original contributions of major significance**, under 8 C.F.R. § 204.5(h)(3)(v); and
2. **A leading or critical role for a distinguished organization or establishment**, under 8 C.F.R. § 204.5(h)(3)(viii), based principally on Ferrymark.

The record does not presently establish a third criterion. It also contains material contradictions concerning the Beneficiary’s employment dates and title, patent status, speaking role, award, and media coverage (Exhibits B–H). Those contradictions must be corrected rather than repeated in a petition.

For these reasons, counsel should **not file the EB-1A petition on the current evidence** and should not submit a supporting statement claiming that three criteria have been satisfied. The proper course is to:

1. correct the curriculum vitae and personal statement;
2. resolve the Halcyon Grid employment discrepancy;
3. strengthen the evidence concerning Ferrymark’s significance and governance;
4. develop a third criterion, preferably judging, high remuneration, or qualifying independent media coverage; and
5. obtain genuinely independent expert and adopter testimony.

Once that evidence is assembled, a complete supporting statement can accurately argue both prongs of the *Kazarian* framework without relying on statements contradicted by the underlying documents.
# AI model or tool vetting memo (one page)

**Tool / model / version:**
**Vendor:**
**Proposed use (one sentence):**
**Prepared by:**            **Date:**

## 1. Data
| Question | Answer | Source (doc, contract, settings page) |
|---|---|---|
| What data classes will be sent? (Public, Internal, Confidential, Restricted) | | |
| Is input data retained? For how long? | | |
| Is input data used to train models? Can that be turned off? | | |
| Where is data processed and stored (region)? | | |
| Is there a signed data agreement or enterprise terms? | | |

## 2. Security
| Question | Answer | Source |
|---|---|---|
| Authentication (SSO, API keys, key rotation) | | |
| Who in our org can access logs and outputs? | | |
| Security certifications or reports available (for example SOC 2) | | |
| What can the tool do on its own (read, write, send, spend)? | | |

## 3. Quality and fit
| Question | Answer |
|---|---|
| How did it perform on our test cases? (link results) | |
| Known failure modes we observed (hallucination, wrong tool, bias probe findings) | |
| What happens when it is down or slow? | |
| Cost per run and per month at expected volume | |

## 4. Governance over time
- Named owner:
- How usage is monitored (audit log, usage report):
- What triggers a review or shutdown:
- How users report problems:

## Recommendation
Approve / approve with conditions / do not approve. Conditions:

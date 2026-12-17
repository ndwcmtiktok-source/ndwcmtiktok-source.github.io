# Agent-native navigation — public static website
This public repository contains static HTML and CSS. Changes here are public even before deployment. Do not add private information, credentials, internal links or unpublished business plans. This is a contribution, not a deployment grant.

## Repository map
| Area | Entry point |
|---|---|
| Homepage | index.html |
| Privacy policy | privacy/index.html |
| Terms of service | terms/index.html |
| Shared styling | style.css |

## Session workflow
Run `python docs/agent-native/agent.py doctor`, `python docs/agent-native/agent.py map --limit 80`, and `python docs/agent-native/agent.py verify`. The helper uses Python standard library and Git only, inventories tracked paths, and does not perform network requests, installs, application tests or deployment. Run `self-test` for synthetic helper checks. Its path filters are not access controls.

Before editing, identify task, goal/non-goals, base, permitted files, tests and independent reviewer. Work on an isolated branch. Inspect navigation, relative links, HTML structure, responsive layout and accessibility in an approved local environment. Do not add external trackers, paid services, private material, or alter legal statements without approval. No deployment or merge without review. Report actual checks, failures, limitations, exact commit and rollback. Maintain manifest references if entry points move. The helper was tested in a synthetic Git fixture; website checks have not been executed as part of this contribution.

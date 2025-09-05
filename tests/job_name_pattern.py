import re
from ansiblelint.rules import AnsibleLintRule

class JobNamePatternRule(AnsibleLintRule):
    id = "JOB001"
    shortdesc = "Job template name must match naming convention"
    description = "Job templates must follow the naming pattern: name|OS|AccessLevel"
    severity = "HIGH"
    tags = ["formatting", "naming"]
    version_added = "v1.0"

    def match(self, file):
        errors = []
        filename = str(file.path)

        if not filename.startswith("job_"):
            return []

        content = file.content
        plays = content if isinstance(content, list) else [content]

        for play in plays:
            if not isinstance(play, dict):
                continue

            job_name = play.get("name")
            if not isinstance(job_name, str):
                errors.append(self.create_matcherror(
                    filename=filename,
                    message="Top-level 'name' must be a string"
                ))
            elif not re.match(r'^[^_]+[^|]*\|(Linux|Windows)\|(RO|RW|ADMIN)$', job_name):
                errors.append(self.create_matcherror(
                    filename=filename,
                    message=f"Invalid job name '{job_name}' — must match: name|OS|AccessLevel"
                ))

        return errors


import re
import yaml
import typing as t
import ansiblelint.rules
import ansiblelint.errors
from ansiblelint.file_utils import Lintable


class JobTemplateNameRule(ansiblelint.rules.AnsibleLintRule):
    id = "JOBTEMPLATE001"
    shortdesc = "Job template entries must have a valid name"
    description = (
        "Each entry in job_templates.yml or job_templates.yaml must have a 'name' attribute "
        "matching the required pattern."
    )
    severity = "HIGH"
    tags = ["job_template"]

    pattern = re.compile(r'^[^_]+[^|]*\|(Linux|Windows)\|(RO|RW|ADMIN)$')
    jobTemplatePattern = re.compile(r'job_templates.ya?ml$')

    def matchlines(self, file:Lintable) -> t.List[ansiblelint.errors.MatchError]:
        path=str(file.path)
        errors=[]

        if self.jobTemplatePattern.match(path) is None:
            return []

        try:
            data = yaml.safe_load(file.content)
        except Exception as e:
            return [self.create_matcherror(
                message=f"YAML parsing error: {e}",
                filename=str(file.path))]

        if not isinstance(data, list):
            return [self.create_matcherror(
                message="YAML root is not a list.",
                filename=str(file.path))]

        if not isinstance(data, list):
            return [self.create_matcherror(
                rule=self,
                message="YAML root is not a list.",
                filename=str(file.path))]
        
        for idx, entry in enumerate(data):
            if not isinstance(entry, dict):
                errors.append(self.create_matcherror(
                    rule=self,
                    message=f"Entry {idx} is not a dictionary.",
                    filename=str(file.path)))
                continue
            if 'name' not in entry:
                errors.append(self.create_matcherror(
                    filename=file,
                    lineno=1,
                    message=f"Entry {idx} missing 'name' attribute."))
                continue
            name = str(entry.get("name"))
            if name == "":
                errors.append(self.create_matcherror(
                    filename=file,
                    lineno=1,
                    message=f"Entry {idx} has empty 'name' attribute."))
                continue
            if self.pattern.match(name) is None:
                errors.append(self.create_matcherror(
                    filename=file,
                    lineno=1,
                    message=f"Entry {idx} does not match required pattern"))

        return errors
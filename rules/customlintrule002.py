import re, yaml, ansiblelint.rules, ansiblelint.errors
import typing as t
from ansiblelint.file_utils import Lintable
from ansiblelint.errors import MatchError

class JobTemplateNameRule(ansiblelint.rules.AnsibleLintRule):
    id = 'CUSTOM002'
    description = 'Ensure job template names meets standard'
    severity = 'HIGH'
    tags = ['extra_vars', 'job_template']
    version_added = 'v4.0.0'

    jobTemplatePattern = re.compile(r'job_templates.ya?ml$')

    def matchyaml(self, file: Lintable) -> t.List[ansiblelint.errors.MatchError]:
        path = str(file.path)
        matches: list[MatchError] = []

        if str(file.base_kind) != "text/yaml":
            return matches
       
        if self.jobTemplatePattern.match(path) is None:
            return matches

        try:
            data = yaml.safe_load(file.content)
        except Exception as e:
            return [self.create_matcherror(
                message=f'YAML parsing error: {e}',
                filename=file,
                lineno=1
            )]
        
        if not isinstance(data, dict):
            return matches

        job_templates = data.get('tower_job_templates', [])
        if not isinstance(job_templates, list):
            return matches
        
        for idx, job_template in enumerate(job_templates):
            if not isinstance(job_template, dict):
                matches.append(self.create_matcherror(
                    filename=file,
                    lineno=1+idx,
                    message=f"Entry {idx} is not a dictionary."))
                continue
            
            if 'extra_vars' not in job_template:
                matches.append(self.create_matcherror(
                    filename=file,
                    lineno=1+idx,
                    message=f"Entry {idx} missing extra_vars attribute."))
                continue

            if not isinstance(job_template['extra_vars'], dict):
                matches.append(self.create_matcherror(
                    filename=file,
                    lineno=1+idx,
                    message=f"Entry {idx} extra_vars attribute is not a dictionary."))
                continue

            extra_vars_dict = job_template['extra_vars']

            if 'playbook_timeout' not in extra_vars_dict:
                matches.append(self.create_matcherror(
                    filename=file,
                    lineno=1+idx,
                    message=f"Entry {idx} missing playbook_timeout in extra_vars."))
                continue

            if not isinstance(extra_vars_dict['playbook_timeout'], int):
                matches.append(self.create_matcherror(
                    filename=file,
                    lineno=1+idx,
                    message=f"Entry {idx} playbook_timeout is not an integer."))
                continue

        return matches
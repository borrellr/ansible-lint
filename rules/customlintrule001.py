import re, yaml, ansiblelint.rules, ansiblelint.errors
import typing as t
from ansiblelint.file_utils import Lintable
from ansiblelint.errors import MatchError

class JobTemplateNameRule(ansiblelint.rules.AnsibleLintRule):
    id = 'CUSTOM001'
    description = 'Ensure job template names meets standard'
    severity = 'HIGH'
    tags = ['name', 'job_template']
    version_added = 'v4.0.0'

    pattern = re.compile(r'^[^_]+[^|]*\|(Linux|Windows)\|(RO|RW|ADMIN)$')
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
                filename=str(file.path),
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
            
            if 'name' not in job_template:
                matches.append(self.create_matcherror(
                    filename=file,
                    lineno=1+idx,
                    message=f"Entry {idx} missing name attribute."))
                continue
            
            if not self.pattern.match(job_template['name']):
                matches.append(self.create_matcherror(
                    message=f"Job template name \"{job_template['name']}\" does not conform to naming standard",
                    filename=file,
                    lineno=idx + 1
                ))

        return matches
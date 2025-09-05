import sys
from ansiblelint.runner import Runner
from ansiblelint.file_utils import Lintable

def run_linter(file_path):
    # Runner now takes only rulesdirs and a list of Lintable objects
    lintables = [Lintable(file_path)]
    runner = Runner(rulesdirs=["."], lintables=lintables)
    matches = runner.run()
    for match in matches:
        print(f"{match.rule.id}: {match.message} in {file_path}")

if __name__ == "__main__":
    valid_yaml = """---
    name: MyJob|Linux|RO
    hosts: all
    tasks:
      - debug:
          msg: "Hello"
    """
    invalid_yaml = """---
    name: _badName|Linux|RW
    hosts: all
    tasks:
      - debug:
          msg: "Fail"
    """
    with open("job_good.yml", "w") as f:
        f.write(valid_yaml)
    with open("job_bad.yml", "w") as f:
        f.write(invalid_yaml)

    print("Testing valid file:")
    run_linter("job_good.yml")

    print("\nTesting invalid file:")
    run_linter("job_bad.yml")


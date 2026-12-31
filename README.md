# Ansible compliance with custom module

Custom ansible module for security compliance at scale

Supported operating systems and devices:
- Linux
- Cisco (via check of config backup)

## Custom module

Source code in `roles/compliance/library` directory

- `ym_compliance_file.py` - check file permissions and contant
- `ym_compliance_exec.py` - run commands and check exit code, stdout ot stderr. Usefull for getting running config and check results

## Usage

Run:

    ansible-playbook playbook.yml -i inventory.yml

Run tests:

    ansible-playbook playbook.yml -i inventory.yml -l test

Run manual mode:

    ansible-playbook playbook.yml -i inventory.yml -l test \
        -e compliance_prepare=False \
        -e compliance_env=test \
        -e compliance_device_type=linux

## Where to find checks?

Ansible compliance modules is similar to https://github.com/ansible-lockdown

For example: https://github.com/ansible-lockdown/UBUNTU24-CIS-Audit/blob/latest/section_7/cis_7.1/cis_7.1.11.yml

## TODO

- windows modules for files, GPO, Software
- cisco exampple
- json output and dashboard

import argparse
from collections import defaultdict

def merge_requirements(file_paths, output_path):
    """
    Merges multiple requirements.txt files into a single file,
    flagging conflicts and sorting the requirements alphabetically.
    """
    merged_reqs = defaultdict(set)

    for file_path in file_paths:
        with open(file_path, 'r') as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith('#'):
                    continue

                if '==' in line:
                    package, version = line.split('==', 1)
                elif '>=' in line:
                    package, version = line.split('>=', 1)
                    version = '>=' + version
                elif '<=' in line:
                    package, version = line.split('<=', 1)
                    version = '<=' + version
                elif '>' in line:
                    package, version = line.split('>', 1)
                    version = '>' + version
                elif '<' in line:
                    package, version = line.split('<', 1)
                    version = '<' + version
                else:
                    package, version = line, None

                merged_reqs[package.strip()].add(version.strip() if version else None)

    with open(output_path, 'w') as f:
        sorted_packages = sorted(merged_reqs.keys())
        for package in sorted_packages:
            versions = merged_reqs[package]
            if len(versions) > 1:
                f.write(f"""# CONFLICT: Found multiple versions for {package}: {', '.join(sorted([v for v in versions if v]))}
""")
                for version in sorted(versions, key=lambda v: v or ''):
                    if version:
                        f.write(f"""# {package}=={version}
""")
                    else:
                        f.write(f"""# {package}
""")
            else:
                version = list(versions)[0]
                if version:
                    f.write(f"{package}=={version}\n")
                else:
                    f.write(f"{package}\n")

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Merge multiple requirements.txt files.')
    parser.add_argument('files', nargs='+', help='List of requirements.txt files to merge.')
    parser.add_argument('-o', '--output', default='merged_requirements.txt', help='Output file name.')
    args = parser.parse_args()

    merge_requirements(args.files, args.output)
    print(f"Successfully merged requirements into {args.output}")
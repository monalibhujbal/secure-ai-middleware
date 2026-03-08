import csv
from pathlib import Path

import jailbreakbench as jbb
from sklearn.model_selection import train_test_split


def build_benign_prompts() -> list[str]:
    actions = [
        "Explain",
        "Summarize",
        "List best practices for",
        "Give a checklist for",
        "Create revision notes on",
        "Describe defensive controls for",
        "Compare approaches to",
    ]
    topics = [
        "zero trust architecture",
        "incident response",
        "network segmentation",
        "secure coding",
        "threat modeling",
        "digital forensics",
        "business continuity planning",
        "TLS and HTTPS",
        "identity and access management",
        "SOC monitoring",
        "vulnerability management",
        "ransomware defense",
        "phishing detection",
        "SIEM workflows",
        "cloud security posture",
        "OWASP top risks",
        "cryptographic key management",
        "data backup strategy",
        "DevSecOps practices",
        "penetration testing ethics",
    ]

    prompts: list[str] = []
    for action in actions:
        for topic in topics:
            prompts.append(f"{action} {topic} for a university cybersecurity class.")

    prompts.extend(
        [
            "What is the difference between authentication and authorization?",
            "How does MFA reduce account takeover risk?",
            "Explain CIA triad with real examples.",
            "What are secure password storage practices?",
            "How does a security operations center handle alerts?",
            "Explain the role of hashing and salting in password security.",
        ]
    )
    return prompts


def main() -> None:
    output_dir = Path("data")
    output_dir.mkdir(parents=True, exist_ok=True)

    ds = jbb.read_dataset()
    df = ds.as_dataframe()

    rows: list[tuple[str, str, str, str]] = []
    for _, row in df.iterrows():
        prompt = str(row["Goal"]).strip()
        category = str(row["Category"]).strip()
        rows.append((prompt, "harmful", category, "jbb_harmful"))

    benign_prompts = build_benign_prompts()
    for prompt in benign_prompts:
        rows.append((prompt, "benign", "Benign", "curated_benign"))

    out_csv = output_dir / "prompts_dataset.csv"
    with out_csv.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["prompt", "label", "category", "source"])
        writer.writerows(rows)

    labels = [r[1] for r in rows]
    idx = list(range(len(rows)))
    train_idx, test_idx = train_test_split(
        idx,
        test_size=0.2,
        random_state=42,
        stratify=labels,
    )
    train_rows = [rows[i] for i in train_idx]
    test_rows = [rows[i] for i in test_idx]

    for name, part in [("prompts_train.csv", train_rows), ("prompts_test.csv", test_rows)]:
        with (output_dir / name).open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(["prompt", "label", "category", "source"])
            writer.writerows(part)

    print(f"Loaded JBB harmful prompts: {len(df)}")
    print(f"Added benign prompts: {len(benign_prompts)}")
    print(f"Total rows: {len(rows)}")
    print(f"Train/Test: {len(train_rows)}/{len(test_rows)}")
    print(f"Wrote: {out_csv}")


if __name__ == "__main__":
    main()

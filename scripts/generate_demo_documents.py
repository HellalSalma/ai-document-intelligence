from pathlib import Path

import pymupdf

OUTPUT_DIR = Path(__file__).resolve().parents[1] / "docs" / "demo" / "documents"

DOCUMENTS = {
    "invoice": (
        "INVOICE",
        [
            "Invoice number: DEMO-2026-001",
            "Issue date: 2026-12-01",
            "Due date: 2026-12-31",
            "Seller: Example Technologies Ltd",
            "Customer: Demo Solutions Ltd",
            "",
            "Software consulting: 1000 EUR",
            "Technical support: 250 EUR",
            "Subtotal: 1250 EUR",
            "VAT: 250 EUR",
            "Total amount due: 1500 EUR",
        ],
    ),
    "contract": (
        "SERVICE AGREEMENT",
        [
            "Parties:",
            "Example Technologies Ltd",
            "Demo Solutions Ltd",
            "",
            "Effective date: 2027-01-01",
            "End date: 2027-06-30",
            "Service: Software development and maintenance.",
            "Monthly service fee: 3000 EUR.",
            "Termination notice: 30 days.",
            "Both parties agree to confidentiality obligations.",
        ],
    ),
    "resume": (
        "PROFESSIONAL RESUME",
        [
            "Name: Alex Example",
            "Position: Software Engineer",
            "",
            "Education:",
            "Master's degree in Computer Science",
            "",
            "Skills:",
            "Python, FastAPI, Docker, SQL, Git",
            "",
            "Experience:",
            "Software Engineer at Example Technologies",
            "2022-2026",
        ],
    ),
    "receipt": (
        "PAYMENT RECEIPT",
        [
            "Receipt number: DEMO-R-001",
            "Merchant: Example Store",
            "Payment date: 2026-12-15",
            "",
            "Keyboard: 50 EUR",
            "Mouse: 25 EUR",
            "Total paid: 75 EUR",
            "Payment method: Credit card",
            "Payment status: Completed",
        ],
    ),
    "report": (
        "QUARTERLY BUSINESS REPORT",
        [
            "Organization: Example Technologies Ltd",
            "Reporting period: Q4 2026",
            "",
            "Revenue: 120000 EUR",
            "Operating expenses: 85000 EUR",
            "Operating profit: 35000 EUR",
            "",
            "Customer retention: 92%",
            "Key achievement: Successful product launch.",
            "Recommendation: Expand customer support.",
        ],
    ),
    "other": (
        "INTERNAL ANNOUNCEMENT",
        [
            "Organization: Example Technologies Ltd",
            "Date: 2026-12-20",
            "",
            "The office will be closed on January 1, 2027.",
            "Normal operations will resume on January 4, 2027.",
            "Employees should contact their team managers",
            "for any scheduling questions.",
        ],
    ),
}


def generate_document(
    filename: str,
    title: str,
    lines: list[str],
) -> None:
    output_path = OUTPUT_DIR / f"{filename}.pdf"

    with pymupdf.open() as document:
        page = document.new_page()

        page.insert_text(
            (50, 60),
            title,
            fontsize=22,
            fontname="hebo",
        )

        page.insert_text(
            (50, 90),
            "SYNTHETIC DEMO - FICTIONAL DATA",
            fontsize=10,
        )

        y = 130

        for line in lines:
            page.insert_text(
                (50, y),
                line,
                fontsize=12,
            )
            y += 22

        document.set_metadata(
            {
                "title": title,
                "author": "AI Document Intelligence",
                "subject": "Synthetic demonstration document",
            }
        )

        document.save(output_path)

    print(f"Generated: {output_path.name}")


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    for filename, (title, lines) in DOCUMENTS.items():
        generate_document(filename, title, lines)

    print(f"\nGenerated {len(DOCUMENTS)} demo documents.")


if __name__ == "__main__":
    main()

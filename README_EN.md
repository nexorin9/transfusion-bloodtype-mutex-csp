# Transfusion Request Blood Type Mutex CSP Real-time Interceptor

Uses CSP (Constraint Satisfaction Problem) modeling to enforce transfusion blood type mutex rules, intercepting blood type/Rh/antibody incompatible requests in real time at order entry, and outputting a ledger-style interception list for the blood bank director's corrective review. Pure rule engine with zero LLM hallucination risk.

## Background

Transfusion requests are a critical step in clinical blood use, but blood type incompatibility errors can lead to severe hemolytic reactions, even endangering patient lives. Traditional incompatibility detection relies on manual verification, which is inefficient and error-prone. This project uses **Constraint Solving (CSP)** technology to model transfusion incompatibility rules, enabling **real-time interception** and **ledger-style corrective action lists**.

## Features

- **ABO Blood Type Incompatibility Detection**: Type O can receive A/B/AB blood but cannot donate to A/B/AB recipients (and vice versa)
- **Rh Factor Incompatibility Detection**: Rh-negative patients cannot receive Rh-positive blood
- **Antibody Screening Incompatibility Detection**: Common antibodies (anti-D, anti-E, anti-C, anti-c, etc.) are incompatible with corresponding Rh antigens
- **Crossmatch Incompatibility Detection**: Transfusion is prohibited when the major crossmatch is positive
- **Pregnancy/Childbearing Status Association**: Rh-negative female patients of childbearing age require attention to anti-D antibody risk
- **Multi-mode Output**: CLI + Flask Web Interface + Ledger Report

## Tech Stack

- Python 3.x + python-constraint (constraint solving)
- Click (CLI)
- Flask (Web service)
- Pandas (data processing)

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### CLI Mode

```bash
# Single check
python cli.py check --patient-blood-type O --patient-rh negative --request-blood-type A

# Batch check
python cli.py batch --input data/sample_requests.csv

# Export report
python cli.py export --input data/sample_requests.csv --output report.csv
```

### Web Mode

```bash
python app.py serve
# Visit http://localhost:5000
```

## Architecture

- `src/rules/` - Rule implementations
  - `blood_type.py` - ABO/Rh blood type incompatibility
  - `antibody.py` - Antibody screening incompatibility
  - `crossmatch.py` - Crossmatch incompatibility
  - `pregnancy.py` - Pregnancy status association
- `src/csp_solver.py` - CSP solver core
- `src/models.py` - Data models
- `src/web/` - Web interface module
- `cli.py` - CLI entry point
- `app.py` - Flask web application entry point
- `config.py` - Application configuration

## Example Output

### CLI Single Check Output

```bash
$ python cli.py check --patient-id P001 --patient-name 张三 \
    --patient-blood-type A --patient-rh positive \
    --request-id R001 --donor-blood-type B --donor-rh positive

╔══════════════════════════════════════════════════════════╗
║           Transfusion Request Compliance Check - R001   ║
╚══════════════════════════════════════════════════════════╝

Patient Info: P001 张三 | Type A Rh(+)
Blood Request: Type B Rh(+) | 2 units | Routine

【Severe】Blood Type Incompatibility - ABO Incompatible
  Patient Type: A, Donor Type: B
  Type A patients can only receive Type A or Type O red blood cell products
  Suggestion: Replace with Type A or Type O donor

【Severe】Rh Factor Incompatibility
  Patient Rh-positive, can receive Rh-negative or Rh-positive donor
  This check passed

Recommended Action: Intercept request, ask blood bank to re-evaluate donor blood type
```

### CLI Batch Check Output

```bash
$ python cli.py batch --input data/sample_requests.csv --output results.json

Batch check completed!
Total: 10 requests
Passed: 7
Intercepted: 3

Interception details saved to results.json
```

### Web Interface Examples

**Home Page** (`/`): Displays system function entry points, with three main entry cards: "Single Check", "Batch Upload", and "Ledger Report".

**Single Check Page** (`/check`):
- Left form: Patient information (blood type, Rh, antibody screening, pregnancy status) and transfusion request (donor blood type, crossmatch result)
- Right result area: Real-time display of check results, violations highlighted in red with severity and suggestions

**Batch Upload Page** (`/batch`):
- File upload area: Supports CSV/Excel format
- Progress display: Batch processing progress bar
- Result preview: Preview of violation records after check completes

**Ledger Report Page** (`/ledger`):
- Table display: List of violation records including patient, request, blood type, violation type, severity, corrective suggestion
- Filter area: Filter by type (emergency/routine), violation type, time range
- Export button: Supports CSV/Excel export for blood bank director corrective review

### Ledger Violation Report Example

| Patient ID | Patient Name | Patient Blood Type | Request ID | Donor Blood Type | Violation Type | Severity | Corrective Suggestion |
|------------|--------------|---------------------|------------|------------------|-----------------|----------|-----------------------|
| P003 | 李四 | Type O Rh(-) | R003 | Type A Rh(+) | Blood Type + Rh Incompatibility | Severe | Replace with Type O Rh(-) donor |
| P007 | 王七 | Type B Rh(+) | R007 | Type B Rh(+) | Major Crossmatch Positive | Absolute Interception | Transfusion prohibited, re-type required |

## Data Files

- `data/sample_requests.csv` - Sample transfusion request data (10 records, including normal and violation cases)
- `data/ledger.json` - Ledger report data storage (used in Web mode)

## License

MIT License

---

## Support the Author

If you find this project helpful, feel free to buy me a coffee! ☕

![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| Chain | Address |
|-------|---------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |

from .asset_reconcile import ReconciliationReport
from .constants import MANIFEST_PATH, REPORT_PATH, DEPLOYMENT_PATH, ASSETS_DIR

def main():
    """
    Main function to execute the reconciliation process.
    """
    report = ReconciliationReport()
    report.reconcile(
        manifest_path=MANIFEST_PATH,
        assets_dir=ASSETS_DIR,
        report_path=REPORT_PATH,
        deployment_path=DEPLOYMENT_PATH
    )
    print(
        "\n========================================",
        "\nReconciliation completed.\n",
        "=========================================\n"
    )


if __name__ == "__main__":
    main()
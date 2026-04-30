
import os
from django.http import FileResponse
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.reports.generator import generate_report


class GenerateReportView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        days = int(request.data.get("days", 7))
        try:
            path = generate_report(days)
        except Exception as exc:  # noqa: BLE001
            return Response({"detail": str(exc)}, status=500)
        filename = os.path.basename(path)
        return Response({
            "filename": filename,
            "path": path,
            "download_url": f"/api/reports/download/{filename}",
        })


class ReportHistoryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        from django.conf import settings
        report_dir = os.path.join(settings.MEDIA_ROOT, "reports")
        items = []
        if os.path.isdir(report_dir):
            for fn in sorted(os.listdir(report_dir), reverse=True):
                if fn.endswith(".pdf"):
                    full = os.path.join(report_dir, fn)
                    items.append({
                        "filename": fn,
                        "size_kb": round(os.path.getsize(full) / 1024, 1),
                        "download_url": f"/api/reports/download/{fn}",
                    })
        return Response(items)


class ReportDownloadView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, filename):
        from django.conf import settings
        path = os.path.join(settings.MEDIA_ROOT, "reports", filename)
        if not os.path.exists(path) or ".." in filename:
            return Response({"detail": "Not found"}, status=404)
        return FileResponse(open(path, "rb"), content_type="application/pdf")

# refactor update 4626

# refactor update 7574

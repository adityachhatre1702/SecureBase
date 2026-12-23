from django.db import models



class FileSecurityScan(models.Model):
    policy_flags = models.JSONField(default=list, blank=True)
    user_id = models.CharField(max_length=255, default="anonymous", db_index=True)
    file_name = models.CharField(max_length=255)
    sha256 = models.CharField(max_length=64, db_index=True)
    verdict = models.CharField(max_length=32, default="pending")
    threat_name = models.CharField(max_length=255, null=True, blank=True)
    engine = models.CharField(max_length=64, default="not_run")
    engine_version = models.CharField(max_length=64, default="n/a")
    document_type = models.CharField(max_length=64, default="UNKNOWN")
    confidence_score = models.FloatField(default=0.0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.file_name} - {self.verdict} - {self.document_type}"



class Contract(models.Model):
    scan = models.OneToOneField(FileSecurityScan, on_delete=models.PROTECT)
    content = models.BinaryField(editable=False)
    document_type = models.CharField(max_length=64)

<#
.SYNOPSIS
PowerShell runner for standalone skill repository sql-time-series-iot-telemetry.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/sql-time-series-iot-telemetry'
)

$ErrorActionPreference = 'Stop'
$SkillId = '068'
$SkillSlug = 'sql-time-series-iot-telemetry'
$RepoUrl = 'https://github.com/vbc-official/sql-time-series-iot-telemetry.git'

$RequiredInputs = @(
    @{ Field = 'Ingestion Rate & Payload'; Detail = 'Events/sec, batch size, and number of tags/metrics per event.' },
    @{ Field = 'Query Patterns'; Detail = 'Latest-value lookups, time-range aggregations, and gap-filling needs.' },
    @{ Field = 'Retention & Downsampling'; Detail = 'Raw retention (e.g., 14 days) vs aggregated retention (e.g., 2 years).' },
    @{ Field = 'Database Platform'; Detail = 'PostgreSQL + partitioning, TimescaleDB, or ClickHouse/DuckDB.' }
)
$Checklist = @(
    'Time-partitioned telemetry DDL with dimension separation and aligned indexes.',
    'Batched ingestion pattern (COPY or multi-row INSERT).',
    'Downsampling rollup SQL (min, max, sum, count) and retention drop schedule.',
    'Partition-pruning verification via EXPLAIN (ANALYZE).'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Storing and Querying High-Volume Time-Series and Telemetry Data'
            Category = 'Database & SQL Engineering'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}

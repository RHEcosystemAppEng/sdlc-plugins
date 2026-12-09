# Bug Description Template

<!-- Copy this template into your project and customize the section tables below
     to match your project's Jira Bug template. The report-bug skill reads these
     tables at runtime to walk users through structured bug reporting, and the
     triage-bug skill reads them to parse incoming reports — common heading
     variants are recognized, and missing sections are reported as gaps rather
     than blocking triage. The setup skill scaffolds this file into new projects.

     Adjust the Section column names and Heading Format values to match the exact
     headings your project's Jira Bug template expects. The heading formats are
     used verbatim when composing the Jira issue description. -->

## Required Sections

<!-- These sections are the creation contract: report-bug walks through them in
     order and will not create a Bug without them. triage-bug treats them as the
     expected shape and reports any that are missing from an incoming Bug. -->

| Section | Heading Format |
|---------|----------------|
| Description | `### **Issue Description**` |
| Steps to reproduce | `### **Steps to Reproduce**` |
| Expected Result | `### **Expected Result**` |
| Actual Result | `### **Actual Result**` |
| Environment / Version | `### **Environment / Version**` |

## Optional Sections

<!-- These sections are offered after all required sections are complete.
     Add or remove rows based on your project's needs. -->

| Section | Heading Format |
|---------|----------------|
| Attachments | `### **Attachments**` |
| Root Cause | `### **Root Cause**` |
| Suggested Fix | `### **Suggested Fix**` |

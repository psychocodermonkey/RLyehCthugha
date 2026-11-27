# RLyehCthugha

**Automated Butane-to-Ignition Conversion and Publishing Service**

A Project R'Lyeh utility | [rlyeh.dev](https://rlyeh.dev)

## Overview

RLyehCthugha is a lightweight, self-contained, containerized service designed to simplify the preparation and distribution of Ignition configuration files for Fedora CoreOS and other Ignition-compatible operating systems.

The service eliminates the need to manually execute Butane, transfer generated Ignition files to a web server, or maintain a dedicated virtual machine for configuration hosting.

Users simply upload a Butane configuration file to a Samba share. RLyehCthugha automatically detects, processes, and publishes the resulting Ignition configuration through an HTTP endpoint.

The service is designed to be independent of the infrastructure it provisions and contains no machine-specific configuration templates, credentials, or provisioning instructions.

By **"designed"** what we really mean is, "if all goes well this is what the project will accomplish".

**Security Note:** Butane and Ignition configurations may contain sensitive provisioning information. The HTTP service is intended for use within trusted networks and does not provide authentication by default. Administrators are responsible for restricting access and preventing unintended public exposure.

## Project Objectives

- Automate Butane-to-Ignition conversion.
- Provide a simple network-accessible configuration upload mechanism.
- Automatically publish generated Ignition configurations over HTTP.
- Retain original source configurations and indicate their processing status.
- Support deployment through both Docker and Podman.
- Minimize resource consumption and external dependencies.
- Provide persistent configuration storage independent of the container lifecycle.
- Remain portable and independent of any specific hosting infrastructure.

## Architecture

RLyehCthugha is designed as a single, self-contained OCI-compatible container image containing the following components:

| Component          | Responsibility                                 |
| ------------------ | ---------------------------------------------- |
| Debian Trixie Slim | Base container operating system                |
| Python 3.13        | Application logic and service coordination     |
| Samba              | Network-accessible configuration upload share  |
| Butane             | Configuration validation and conversion        |
| HTTP Server        | Distribution of generated Ignition files       |

Python application functionality will rely exclusively on the Python standard library. No third-party Python packages are required.

The container will support independently mapped host ports, allowing deployment alongside existing containerized services without requiring a dedicated IP address or virtual machine.

## Processing Workflow

### 1. Configuration Upload

Users upload Butane configuration files to the Samba upload share.

Only files with the `.bu` extension are eligible for automatic processing.

Example:

`server.bu`

The upload directory is persistent and retains source configurations following processing.

### 2. File Detection

The application scans the upload directory every 15 seconds for eligible Butane configuration files.

Filesystem polling is intentionally used instead of filesystem notification libraries or open-file monitoring mechanisms to minimize complexity and external dependencies.

### 3. File Stability Verification

Before processing a detected file, the application verifies that the file has stopped changing.

The following attributes are monitored:

- File size
- Last modification timestamp

Three consecutive identical readings, separated by two-second intervals, are required before processing begins.

If either attribute changes, the stability counter is reset.

This provides a practical safeguard against processing incomplete network uploads without introducing complex filesystem monitoring or locking mechanisms.

File stability is treated as a practical heuristic rather than an absolute guarantee that the uploading client has closed the file.

### 4. Butane Conversion

Once a file is considered stable, the application invokes Butane to validate and convert the source configuration into an Ignition configuration.

Generated output is initially written to a temporary file.

Successful conversion requires both a successful Butane exit status and valid generated output.

The completed Ignition configuration is then atomically published to the persistent output directory.

### 5. Processing Results

The original Butane configuration is retained and renamed according to the processing result.

| Extension | Status     | Description                             |
| --------- | ---------- | --------------------------------------- |
| `.bu`     | Pending    | Awaiting automatic processing           |
| `.PASS`   | Successful | Successfully converted and published    |
| `.FAILED` | Failed     | Conversion unsuccessful after one retry |
| `.ign`    | Published  | Generated Ignition configuration        |

#### Successful Conversion

A successful conversion produces the corresponding `.ign` file in the output directory and renames the original `.bu` file to `.PASS`.

Example:

- Upload: `server.bu`
- Retained source: `server.PASS`
- Published configuration: `server.ign`

The `.PASS` extension indicates successful conversion and publication. It does not indicate that the generated configuration has been successfully applied to a target system.

#### Failed Conversion

If the initial conversion attempt fails, the application retries the conversion once.

If the second attempt also fails, the original source file is renamed to `.FAILED` and retained in the upload directory.

Example:

- Upload: `server.bu`
- Retained source: `server.FAILED`
- Published configuration: No new output

Conversion errors will be recorded in the application logs.

Previously published Ignition configurations remain unchanged when a subsequent conversion fails.

### 6. File Replacement and Retention

Existing `.PASS`, `.FAILED`, and `.ign` files may be overwritten by subsequent processing results with matching filenames.

Historical versions are not automatically retained.

The application ignores `.PASS` and `.FAILED` files during directory scans. The source file extension serves as the processing state, eliminating the need for a database or separate processing registry.

A previously processed configuration may be submitted again by restoring its `.bu` extension or uploading a replacement file.

Successful and failed source configurations are retained independently.

### 7. Ignition Publication

Successfully generated Ignition configurations are made available through the container's HTTP service.

Example:

`https://butane.example.com/server.ign`

Published configurations remain available indefinitely unless manually removed or replaced by a subsequent successful conversion.

HTTPS termination and FQDN routing may be provided by an external reverse proxy.

## Persistent Storage

The service uses two logically separate persistent storage locations.

| Directory | Purpose                                                        |
| --------- | -------------------------------------------------------------- |
| `/upload` | Incoming Butane configurations and retained processing results |
| `/output` | Published Ignition configurations                              |

The upload directory is exposed through Samba.

The output directory is exposed through the HTTP service.

Separating these directories prevents source configurations and failed conversion results from being unintentionally published through the HTTP endpoint.

Both directories will be backed by persistent container storage to preserve their contents across container restarts, replacements, and image updates.

## Design Principles

RLyehCthugha intentionally favors simplicity over unnecessary infrastructure and application complexity.

The following design decisions have been established:

- A single, self-contained container image.
- Debian Trixie Slim as the base image.
- Python standard library functionality only.
- Periodic directory polling rather than event-driven filesystem monitoring.
- File size and modification timestamp stability verification.
- A single retry following conversion failure.
- Extension-based processing state.
- Atomic publication of generated configurations.
- Persistent storage for source and generated configurations.
- No database or external processing queue.
- No dedicated virtual machine or container IP address requirement.
- No automatic historical configuration versioning.
- No infrastructure-specific configuration embedded in the image.

## Project Status

**Early Development**

The initial repository structure, development environment, project architecture, and processing behavior have been established.

The following implementation details remain outstanding:

- Container image definition and dependency installation.
- Butane version selection and installation method.
- Container process management and service initialization.
- Samba authentication and configuration.
- Python application implementation.
- HTTP service implementation.
- Persistent volume and port configuration.
- Container build and deployment testing.
- Automated image builds and distribution.

## AI Usage

AI tools are used in this project as development support for understanding the codebase, tracking build nuances, reviewing changes, investigating issues, and improving documentation.

AI-generated output is not treated as authoritative. Contributions are expected to be reviewed, tested, and understood by the person submitting them. AI may be used by contributors, but it must be used as tooling, not as a substitute for engineering judgment.

This project allows AI-assisted work. It does not accept unchecked AI-generated code, broad automated rewrites, or changes that the contributor cannot explain and maintain.
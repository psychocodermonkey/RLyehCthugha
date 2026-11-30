# RLyehCthugha

**Automated Butane-to-Ignition Conversion and Publishing Service**

A Project R'Lyeh utility | [rlyeh.dev](https://rlyeh.dev)

## Overview

RLyehCthugha is a lightweight, self-contained, containerized service designed to simplify the preparation and distribution of Ignition configuration files for Fedora CoreOS and other Ignition-compatible operating systems.

Users upload Butane configuration files to a Samba share. RLyehCthugha automatically detects, translates, validates, and publishes the resulting Ignition configurations through an HTTP endpoint.

The service eliminates the need to manually execute Butane, transfer generated configurations to a web server, or maintain dedicated infrastructure for configuration hosting.

RLyehCthugha is built on Fedora Minimal, uses the Python standard library, and is designed for deployment through Docker or Podman.

## Security Notice

**This service is intended for use within trusted networks and should not be directly exposed to the public internet.**

Both the Samba upload share and HTTP publishing service provide anonymous access. Authentication, authorization, and HTTPS termination are not implemented within the application.

Butane and Ignition configurations may contain sensitive provisioning information. Administrators are responsible for restricting access through appropriate network segmentation, firewall policies, or external access controls.

## Network Configuration

The container exposes the following TCP ports:

| Port | Protocol | Purpose |
| --- | --- | --- |
| 445 | SMB | Configuration upload |
| 8080 | HTTP | Ignition configuration publishing |

Host ports may be mapped independently of container ports. Mapping SMB to the standard TCP port 445 is recommended for native client compatibility.

Binding TCP port 445 may require a rootful container runtime.

## Persistent Storage

The container uses two separate storage directories:

| Directory | Purpose |
| --- | --- |
| `/upload` | Incoming Butane configurations and retained processing results |
| `/output` | Generated Ignition configurations |

Both directories should be backed by persistent container storage.

The container automatically initializes ownership and permissions for both storage directories during startup using its `cthugha` service account.

When using bind mounts, these ownership and permission changes also apply to the corresponding host directories. Existing directory contents are not recursively modified.

The container runtime must permit these changes. Appropriate SELinux labeling is required where applicable and is configured by the included Compose file.

## Build and Deployment

Clone the repository and execute the following commands from the project directory.

Create the persistent storage directories:

```bash
mkdir -p data/upload data/output
```

**Docker:**

```bash
docker compose up -d --build
```

**Podman:**

```bash
sudo podman compose up -d --build
```

The included `compose.yaml` builds the container image locally, configures persistent storage, maps the required network ports, and establishes a restart policy.

Storage directory ownership and permissions are automatically initialized during container startup. Manual ownership changes are not required for standard rootful deployments.

The Compose configuration may be modified to accommodate existing infrastructure, alternative storage locations, or custom host port mappings.

When deploying through a container management platform such as Portainer, the image may be built separately and referenced by the deployment stack.

## Usage

Connect to the Samba share using the hostname or IP address of the container host.

**Windows:**

```text
\\container-host\upload
```

**macOS and Linux:**

```text
smb://container-host/upload
```

Connect anonymously or as Guest.

Some Windows installations restrict anonymous SMB access through client security policies. Administrators should evaluate these restrictions before modifying system-wide SMB security settings.

Upload a valid Butane configuration with the `.bu` extension.

The application automatically processes the configuration and makes the generated Ignition file available through HTTP.

```text
http://container-host:8080/server.ign
```

The HTTP endpoint also provides a directory listing of generated configurations.

## Processing Behavior

The application scans the upload directory following a 15-second polling interval.

Before processing a configuration, file size and modification timestamps are monitored to establish file stability. Three consecutive identical readings, separated by two-second intervals, are required.

Configurations are translated using Butane in strict mode and independently validated using `ignition-validate`.

Unsuccessful processing attempts are retried once.

The original source configuration is retained and renamed according to the processing result.

| Extension | Description |
| --- | --- |
| `.bu` | Awaiting or undergoing processing |
| `.PASS` | Successfully translated and validated |
| `.FAILED` | Processing unsuccessful after one retry |
| `.ign` | Generated Ignition configuration |

For example, uploading `server.bu` results in `server.PASS` and a published `server.ign` following successful processing.

### File Replacement and Retention

Existing files with matching filenames may be overwritten. Historical versions are not automatically retained.

If processing fails, the corresponding Ignition output is removed, including any previously published configuration with the same filename.

Successful and failed source configurations are retained independently. Always verify the result of the current submission before retrieving its generated configuration.

Ignition output is written directly to the destination file. Wait for successful processing before using the generated configuration.

Published Ignition configurations are retained as long as their corresponding `.PASS` files exist. Deleting a `.PASS` file through the Samba share automatically removes its corresponding `.ign` file during the next cleanup cycle.

Previously processed configurations may be resubmitted by restoring their `.bu` extension. The existing Ignition configuration is removed and regenerated through the normal translation and validation process.

All routine configuration management can be performed through the Samba upload share without requiring direct access to the output directory.

## Reverse Proxy Configuration

The HTTP publishing service may be placed behind an external reverse proxy to provide HTTPS termination and hostname-based routing.

Example:

```text
https://butane.example.com/server.ign
```

Configure the reverse proxy to forward requests to the container host's mapped HTTP port.

| Setting | Example |
| --- | --- |
| Hostname | `butane.example.com` |
| Upstream protocol | HTTP |
| Upstream host | Container host IP or hostname |
| Upstream port | Mapped HTTP port |
| TLS termination | Reverse proxy |

DNS configuration, TLS certificates, authentication, and access policies are managed externally.

The Samba service is accessed separately and does not require HTTP reverse proxy configuration.

Ensure any externally implemented authentication or access restrictions are compatible with the intended provisioning environment.

## Service Management

RLyehCthugha manages and supervises the Samba service, HTTP service, and background conversion worker.

Unexpected termination of a required service causes the application to shut down with a nonzero exit code, allowing the container runtime to recover through its configured restart policy.

Individual configuration processing failures do not terminate the application.

Application activity, processing results, and diagnostic information are available through standard container logs.

## Project Status

**Version 0.1.0 | Active Development**

Core application functionality has been implemented and functionally tested using Podman. Deployment configuration and final integration testing are ongoing.

## AI Usage

AI tools are used in this project as development support for understanding the codebase, tracking build nuances, reviewing changes, investigating issues, and improving documentation.

AI-generated output is not treated as authoritative. Contributions are expected to be reviewed, tested, and understood by the person submitting them. AI may be used by contributors, but it must be used as tooling, not as a substitute for engineering judgment.

This project allows AI-assisted work. It does not accept unchecked AI-generated code, broad automated rewrites, or changes that the contributor cannot explain and maintain.
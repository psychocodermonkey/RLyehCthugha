
FROM registry.fedoraproject.org/fedora-minimal:45

# Install application dependencies
RUN dnf install -y --setopt=install_weak_deps=False \
    python3 \
    samba \
    butane \
    ignition-validate \
    && dnf clean all

# Create service account and persistent directories
RUN useradd --system --no-create-home --shell /sbin/nologin flambae \
    && install -d -o flambae -g flambae -m 0775 /upload \
    && install -d -o flambae -g flambae -m 0755 /output

# Install and validate Samba configuration
COPY config/smb.conf /etc/samba/smb.conf
RUN testparm -s /etc/samba/smb.conf

# Service ports
EXPOSE 445/tcp
EXPOSE 8080/tcp

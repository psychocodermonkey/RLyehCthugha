
FROM registry.fedoraproject.org/fedora-minimal:45

# Install application dependencies
RUN dnf install -y --setopt=install_weak_deps=False \
    python3 \
    samba \
    butane \
    ignition-validate \
    && dnf clean all

# Create service account and persistent directories
RUN useradd --system --no-create-home --shell /sbin/nologin cthugha \
  && install -d -o cthugha -g cthugha -m 0775 /upload \
  && install -d -o cthugha -g cthugha -m 0755 /output

# Install and validate Samba configuration
COPY config/smb.conf /etc/samba/smb.conf
RUN testparm -s /etc/samba/smb.conf

# Service ports
EXPOSE 445/tcp
EXPOSE 8080/tcp

# Install application
WORKDIR /app
COPY app/cthugha.py /app/cthugha.py

# Application entry point
COPY entrypoint.sh /app/entrypoint.sh
RUN chmod 0755 /app/entrypoint.sh

ENTRYPOINT ["/app/entrypoint.sh"]

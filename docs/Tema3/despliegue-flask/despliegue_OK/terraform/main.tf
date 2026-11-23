data "aws_ami" "ubuntu" {
  most_recent = true
  owners      = ["099720109477"]

  filter {
    name   = "name"
    values = ["ubuntu/images/hvm-ssd-gp3/ubuntu-noble-${var.ubuntu_version}-amd64-server-*"]
  }

  filter {
    name   = "virtualization-type"
    values = ["hvm"]
  }
}

data "aws_vpc" "default" {
  default = true
}

data "aws_subnets" "default" {
  filter {
    name   = "vpc-id"
    values = [data.aws_vpc.default.id]
  }
}

resource "random_id" "key_suffix" {
  byte_length = 4
}

resource "tls_private_key" "flask_ok" {
  algorithm = "RSA"
  rsa_bits  = 4096
}

resource "aws_key_pair" "flask_ok" {
  key_name   = "flask-ok-key-${random_id.key_suffix.hex}"
  public_key = tls_private_key.flask_ok.public_key_openssh

  tags = merge(var.common_tags, {
    Name = "flask-ok-key-${random_id.key_suffix.hex}"
  })
}

resource "local_file" "private_key" {
  content             = tls_private_key.flask_ok.private_key_pem
  filename            = "${path.module}/flask-ok-key-${random_id.key_suffix.hex}.pem"
  file_permission     = "0400"
  directory_permission = "0755"
}

resource "aws_security_group" "flask" {
  name        = "flask-ok-sg"
  description = "Acceso SSH y HTTP para el despliegue Flask OK"
  vpc_id      = data.aws_vpc.default.id

  ingress {
    description = "SSH"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = [var.allowed_ssh_cidr]
  }

  ingress {
    description = "HTTP"
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = [var.allowed_http_cidr]
  }

  egress {
    description = "Salida a Internet"
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = merge(var.common_tags, {
    Name = "flask-ok-sg"
  })
}

resource "aws_instance" "flask_ok" {
  ami                    = data.aws_ami.ubuntu.id
  instance_type          = var.instance_type
  key_name               = aws_key_pair.flask_ok.key_name
  subnet_id              = data.aws_subnets.default.ids[0]
  vpc_security_group_ids = [aws_security_group.flask.id]
  depends_on             = [local_file.private_key]

  user_data = templatefile("${path.module}/user_data.sh", {
    hostname = "flask-ok"
  })

  tags = merge(var.common_tags, {
    Name = "flask-ok"
  })

  provisioner "remote-exec" {
    inline = [
      "cloud-init status --wait || true",
      "while ! test -x /usr/bin/python3 || ! test -x /usr/sbin/nginx; do sleep 5; done"
    ]

    connection {
      type        = "ssh"
      user        = "ubuntu"
      private_key = tls_private_key.flask_ok.private_key_pem
      host        = self.public_ip
    }
  }
}

resource "aws_eip" "flask_ok" {
  instance = aws_instance.flask_ok.id
  domain   = "vpc"

  tags = merge(var.common_tags, {
    Name = "eip-flask-ok"
  })
}

resource "local_file" "ansible_inventory" {
  content = templatefile("${path.module}/inventory.tpl", {
    ip          = aws_eip.flask_ok.public_ip
    key_path    = abspath(local_file.private_key.filename)
  })
  filename = "${path.module}/../ansible/inventory/hosts.ini"
}

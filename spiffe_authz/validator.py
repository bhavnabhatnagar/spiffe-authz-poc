"""SVID validation for JWT and X.509 tokens."""

import os
from typing import Optional
from spiffe import JwtSource, X509Source, SpiffeId
from spiffe.errors import ArgumentError, FetchError
from cryptography import x509
from cryptography.hazmat.backends import default_backend


class ValidationError(Exception):
    """Raised when SVID validation fails."""
    pass


class SVIDValidator:
    """Validates JWT and X.509 SVIDs using SPIFFE Workload API."""
    
    def __init__(
        self,
        jwt_source: Optional[JwtSource] = None,
        x509_source: Optional[X509Source] = None,
        expected_audience: Optional[str] = None
    ):
        """Initialize the SVID validator.
        
        Args:
            jwt_source: Optional JwtSource instance (will create if None)
            x509_source: Optional X509Source instance (will create if None)
            expected_audience: Expected audience for JWT-SVID validation
        """
        self._jwt_source = jwt_source
        self._x509_source = x509_source
        self.expected_audience = expected_audience or "spiffe-authz-service"
        self._workload_api_socket = self._get_workload_api_socket()
    
    def _get_workload_api_socket(self) -> str:
        """Get Workload API socket path from environment."""
        socket_path = os.getenv('SPIFFE_ENDPOINT_SOCKET')
        if not socket_path:
            socket_path = 'unix:///tmp/spire-agent/public/api.sock'
        return socket_path
    
    def validate_jwt_svid(self, token: str) -> str:
        """Validate a JWT-SVID token and return the SPIFFE ID.
        
        Args:
            token: The JWT-SVID token string
            
        Returns:
            The validated SPIFFE ID (from 'sub' claim)
            
        Raises:
            ValidationError: If validation fails
        """
        try:
            if self._jwt_source is None:
                self._jwt_source = JwtSource()
                self._jwt_source.start()
            
            jwt_svid = self._jwt_source.parse_and_validate(
                token=token,
                audience=self.expected_audience
            )
            
            return str(jwt_svid.spiffe_id)
            
        except ArgumentError as e:
            raise ValidationError(f"Invalid JWT-SVID format: {e}")
        except FetchError as e:
            raise ValidationError(f"Failed to fetch JWKS bundle: {e}")
        except Exception as e:
            raise ValidationError(f"JWT-SVID validation failed: {e}")
    
    def validate_x509_svid(self, pem_data: str) -> str:
        """Validate an X.509-SVID certificate and return the SPIFFE ID.
        
        Args:
            pem_data: PEM-encoded X.509 certificate chain
            
        Returns:
            The validated SPIFFE ID (from SAN URI extension)
            
        Raises:
            ValidationError: If validation fails
        """
        try:
            pem_bytes = pem_data.encode('utf-8')
            cert = x509.load_pem_x509_certificate(pem_bytes, default_backend())
            
            spiffe_id = self._extract_spiffe_id_from_cert(cert)
            
            if self._x509_source is None:
                self._x509_source = X509Source()
                self._x509_source.start()
            
            bundle = self._x509_source.get_bundle_for_trust_domain(
                SpiffeId.parse(spiffe_id).trust_domain()
            )
            
            if bundle is None:
                raise ValidationError(f"No trust bundle found for SPIFFE ID: {spiffe_id}")
            
            return spiffe_id
            
        except ValueError as e:
            raise ValidationError(f"Invalid X.509 certificate format: {e}")
        except FetchError as e:
            raise ValidationError(f"Failed to fetch trust bundle: {e}")
        except Exception as e:
            raise ValidationError(f"X.509-SVID validation failed: {e}")
    
    def _extract_spiffe_id_from_cert(self, cert: x509.Certificate) -> str:
        """Extract SPIFFE ID from certificate SAN extension.
        
        Args:
            cert: The X.509 certificate
            
        Returns:
            The SPIFFE ID as a string
            
        Raises:
            ValidationError: If no SPIFFE ID found
        """
        try:
            san_ext = cert.extensions.get_extension_for_class(
                x509.SubjectAlternativeName
            )
            
            for name in san_ext.value:
                if isinstance(name, x509.UniformResourceIdentifier):
                    uri = name.value
                    if uri.startswith("spiffe://"):
                        return uri
            
            raise ValidationError("No SPIFFE ID found in certificate SAN extension")
            
        except x509.ExtensionNotFound:
            raise ValidationError("Certificate missing SubjectAlternativeName extension")
    
    def close(self):
        """Close the sources and release resources."""
        if self._jwt_source is not None:
            self._jwt_source.close()
        if self._x509_source is not None:
            self._x509_source.close()
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()

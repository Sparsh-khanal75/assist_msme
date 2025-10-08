import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate, useNavigate, useLocation } from 'react-router-dom';
import axios from 'axios';
import { toast, Toaster } from 'sonner';
import './App.css';

// Import Shadcn components
import { Button } from './components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from './components/ui/card';
import { Input } from './components/ui/input';
import { Label } from './components/ui/label';
import { Tabs, TabsContent, TabsList, TabsTrigger } from './components/ui/tabs';
import { Badge } from './components/ui/badge';
import { Alert, AlertDescription } from './components/ui/alert';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from './components/ui/table';
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle, DialogTrigger } from './components/ui/dialog';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from './components/ui/select';
import { Textarea } from './components/ui/textarea';
import { Progress } from './components/ui/progress';
import { Separator } from './components/ui/separator';
import { Sheet, SheetContent, SheetDescription, SheetHeader, SheetTitle, SheetTrigger } from './components/ui/sheet';

// Icons
import { 
  Package, 
  BarChart3, 
  Users, 
  ShoppingCart, 
  AlertTriangle, 
  Plus, 
  Upload, 
  Search, 
  Bell, 
  Settings, 
  LogOut,
  TrendingUp,
  FileText,
  MapPin,
  Star,
  Clock,
  DollarSign,
  CheckCircle,
  XCircle,
  Edit,
  Trash2,
  Filter,
  Download,
  RefreshCw
} from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// Auth Context
const AuthContext = React.createContext();

const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const [token, setToken] = useState(localStorage.getItem('token'));

  useEffect(() => {
    if (token) {
      axios.defaults.headers.common['Authorization'] = `Bearer ${token}`;
      const userData = localStorage.getItem('user');
      if (userData) {
        setUser(JSON.parse(userData));
      }
    }
    setLoading(false);
  }, [token]);

  const login = (tokenData, userData) => {
    localStorage.setItem('token', tokenData);
    localStorage.setItem('user', JSON.stringify(userData));
    setToken(tokenData);
    setUser(userData);
    axios.defaults.headers.common['Authorization'] = `Bearer ${tokenData}`;
  };

  const logout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    setToken(null);
    setUser(null);
    delete axios.defaults.headers.common['Authorization'];
  };

  return (
    <AuthContext.Provider value={{ user, login, logout, loading }}>
      {children}
    </AuthContext.Provider>
  );
};

// Login Component
const LoginPage = () => {
  const [isLogin, setIsLogin] = useState(true);
  const [loading, setLoading] = useState(false);
  const [formData, setFormData] = useState({
    email: '',
    password: '',
    business_name: '',
    phone: ''
  });
  const { login } = React.useContext(AuthContext);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    
    try {
      const endpoint = isLogin ? '/auth/login' : '/auth/signup';
      const payload = isLogin 
        ? { email: formData.email, password: formData.password }
        : formData;
      
      const response = await axios.post(`${API}${endpoint}`, payload);
      
      login(response.data.access_token, response.data.user);
      toast.success(isLogin ? 'Welcome back!' : 'Account created successfully!');
      
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Authentication failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100 flex items-center justify-center p-4">
      <Card className="w-full max-w-md shadow-xl border-0 bg-white/80 backdrop-blur-sm" data-testid="auth-card">
        <CardHeader className="text-center space-y-1">
          <CardTitle className="text-2xl font-bold text-slate-800">MSME Supply Chain</CardTitle>
          <CardDescription className="text-slate-600">
            {isLogin ? 'Sign in to your account' : 'Create your business account'}
          </CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSubmit} className="space-y-4">
            {!isLogin && (
              <>
                <div className="space-y-2">
                  <Label htmlFor="business_name">Business Name</Label>
                  <Input
                    id="business_name"
                    data-testid="business-name-input"
                    placeholder="Your Business Name"
                    value={formData.business_name}
                    onChange={(e) => setFormData(prev => ({...prev, business_name: e.target.value}))}
                    required
                  />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="phone">Phone</Label>
                  <Input
                    id="phone"
                    data-testid="phone-input"
                    placeholder="+91-XXXXX-XXXXX"
                    value={formData.phone}
                    onChange={(e) => setFormData(prev => ({...prev, phone: e.target.value}))}
                    required
                  />
                </div>
              </>
            )}
            <div className="space-y-2">
              <Label htmlFor="email">Email</Label>
              <Input
                id="email"
                type="email"
                data-testid="email-input"
                placeholder="your@email.com"
                value={formData.email}
                onChange={(e) => setFormData(prev => ({...prev, email: e.target.value}))}
                required
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="password">Password</Label>
              <Input
                id="password"
                type="password"
                data-testid="password-input"
                placeholder="••••••••"
                value={formData.password}
                onChange={(e) => setFormData(prev => ({...prev, password: e.target.value}))}
                required
              />
            </div>
            <Button
              type="submit"
              className="w-full bg-emerald-600 hover:bg-emerald-700 text-white"
              disabled={loading}
              data-testid="submit-button"
            >
              {loading ? (
                <RefreshCw className="w-4 h-4 animate-spin mr-2" />
              ) : null}
              {isLogin ? 'Sign In' : 'Create Account'}
            </Button>
          </form>
          
          <div className="mt-4 text-center">
            <Button
              variant="link"
              onClick={() => setIsLogin(!isLogin)}
              data-testid="toggle-auth-mode"
              className="text-slate-600"
            >
              {isLogin ? "Don't have an account? Sign up" : "Already have an account? Sign in"}
            </Button>
          </div>
          
          <div className="mt-4 p-3 bg-blue-50 rounded-lg">
            <p className="text-sm text-blue-800 font-medium">Demo Account:</p>
            <p className="text-xs text-blue-600">Email: demo@msme.com | Password: demo123</p>
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

// Dashboard Layout
const DashboardLayout = ({ children }) => {
  const { user, logout } = React.useContext(AuthContext);
  const location = useLocation();
  const navigate = useNavigate();
  
  const navigation = [
    { name: 'Inventory', href: '/dashboard', icon: Package, current: location.pathname === '/dashboard' },
    { name: 'Analytics', href: '/analytics', icon: BarChart3, current: location.pathname === '/analytics' },
    { name: 'Suppliers', href: '/suppliers', icon: Users, current: location.pathname === '/suppliers' },
    { name: 'Purchase Orders', href: '/orders', icon: ShoppingCart, current: location.pathname === '/orders' },
  ];

  return (
    <div className="flex h-screen bg-slate-50">
      {/* Sidebar */}
      <div className="w-64 bg-white shadow-sm border-r border-slate-200">
        <div className="p-6">
          <h1 className="text-xl font-bold text-slate-800">MSME Supply Chain</h1>
          <p className="text-sm text-slate-500 mt-1">{user?.business_name}</p>
        </div>
        
        <nav className="px-4 space-y-2">
          {navigation.map((item) => {
            const Icon = item.icon;
            return (
              <Button
                key={item.name}
                variant={item.current ? "default" : "ghost"}
                className={`w-full justify-start ${item.current ? 'bg-emerald-600 hover:bg-emerald-700 text-white' : 'text-slate-600 hover:text-slate-800'}`}
                onClick={() => navigate(item.href)}
                data-testid={`nav-${item.name.toLowerCase().replace(' ', '-')}`}
              >
                <Icon className="w-4 h-4 mr-3" />
                {item.name}
              </Button>
            );
          })}
        </nav>
        
        <div className="absolute bottom-0 left-0 right-0 w-64 p-4 border-t border-slate-200">
          <Button
            variant="ghost"
            className="w-full justify-start text-slate-600"
            onClick={logout}
            data-testid="logout-button"
          >
            <LogOut className="w-4 h-4 mr-3" />
            Logout
          </Button>
        </div>
      </div>
      
      {/* Main Content */}
      <div className="flex-1 flex flex-col overflow-hidden">
        {/* Top Bar */}
        <div className="bg-white border-b border-slate-200 px-6 py-4 flex items-center justify-between">
          <div>
            <h2 className="text-lg font-semibold text-slate-800">
              {navigation.find(item => item.current)?.name || 'Dashboard'}
            </h2>
          </div>
          <div className="flex items-center space-x-4">
            <Button size="sm" variant="outline" data-testid="seed-data-button" onClick={() => seedSampleData()}>
              <Upload className="w-4 h-4 mr-2" />
              Seed Sample Data
            </Button>
            <div className="text-sm text-slate-600">
              <MapPin className="w-4 h-4 inline mr-1" />
              {user?.city || 'Location not set'}
            </div>
          </div>
        </div>
        
        {/* Content */}
        <div className="flex-1 overflow-auto p-6">
          {children}
        </div>
      </div>
    </div>
  );
};

// Inventory Dashboard Component
const InventoryDashboard = () => {
  const [stats, setStats] = useState({ total_skus: 0, low_stock_count: 0, critical_stock_count: 0, inventory_value: 0 });
  const [products, setProducts] = useState([]);
  const [alerts, setAlerts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showAddProduct, setShowAddProduct] = useState(false);
  const [editingProduct, setEditingProduct] = useState(null);
  const [newProduct, setNewProduct] = useState({
    sku: '', name: '', category: '', quantity: 0, reorder_point: 10, unit_price: 0, expiry_date: ''
  });

  const fetchInventoryData = async () => {
    try {
      const [statsRes, productsRes, alertsRes] = await Promise.all([
        axios.get(`${API}/inventory/stats`),
        axios.get(`${API}/inventory/products`),
        axios.get(`${API}/inventory/alerts`)
      ]);
      
      setStats(statsRes.data);
      setProducts(productsRes.data);
      setAlerts(alertsRes.data);
    } catch (error) {
      toast.error('Failed to fetch inventory data');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchInventoryData();
  }, []);

  const handleAddProduct = async (e) => {
    e.preventDefault();
    try {
      await axios.post(`${API}/inventory/products`, newProduct);
      toast.success('Product added successfully');
      setShowAddProduct(false);
      setNewProduct({ sku: '', name: '', category: '', quantity: 0, reorder_point: 10, unit_price: 0, expiry_date: '' });
      fetchInventoryData();
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Failed to add product');
    }
  };

  const handleUpdateProduct = async (productId, updates) => {
    try {
      await axios.put(`${API}/inventory/products/${productId}`, updates);
      toast.success('Product updated successfully');
      fetchInventoryData();
    } catch (error) {
      toast.error('Failed to update product');
    }
  };

  const handleDeleteProduct = async (productId) => {
    if (window.confirm('Are you sure you want to delete this product?')) {
      try {
        await axios.delete(`${API}/inventory/products/${productId}`);
        toast.success('Product deleted successfully');
        fetchInventoryData();
      } catch (error) {
        toast.error('Failed to delete product');
      }
    }
  };

  const handleReorder = async (productId) => {
    try {
      const response = await axios.post(`${API}/inventory/products/${productId}/reorder`);
      toast.success('Reorder suggestion generated');
      // You could navigate to purchase orders or show a modal here
    } catch (error) {
      toast.error('Failed to generate reorder');
    }
  };

  const getStockStatus = (quantity, reorderPoint) => {
    if (quantity === 0) return { color: 'bg-red-100 text-red-800', label: 'Out of Stock' };
    if (quantity < reorderPoint) return { color: 'bg-red-100 text-red-800', label: 'Critical' };
    if (quantity < reorderPoint * 2) return { color: 'bg-yellow-100 text-yellow-800', label: 'Low Stock' };
    return { color: 'bg-green-100 text-green-800', label: 'In Stock' };
  };

  if (loading) return <div className="flex items-center justify-center h-64"><RefreshCw className="w-6 h-6 animate-spin" /></div>;

  return (
    <div className="space-y-6" data-testid="inventory-dashboard">
      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center">
              <Package className="h-8 w-8 text-blue-600" />
              <div className="ml-4">
                <p className="text-sm font-medium text-slate-600">Total SKUs</p>
                <p className="text-2xl font-bold text-slate-900" data-testid="total-skus">{stats.total_skus}</p>
              </div>
            </div>
          </CardContent>
        </Card>
        
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center">
              <AlertTriangle className="h-8 w-8 text-yellow-600" />
              <div className="ml-4">
                <p className="text-sm font-medium text-slate-600">Low Stock</p>
                <p className="text-2xl font-bold text-slate-900" data-testid="low-stock-count">{stats.low_stock_count}</p>
              </div>
            </div>
          </CardContent>
        </Card>
        
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center">
              <XCircle className="h-8 w-8 text-red-600" />
              <div className="ml-4">
                <p className="text-sm font-medium text-slate-600">Critical Items</p>
                <p className="text-2xl font-bold text-slate-900" data-testid="critical-items-count">{stats.critical_stock_count}</p>
              </div>
            </div>
          </CardContent>
        </Card>
        
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center">
              <DollarSign className="h-8 w-8 text-emerald-600" />
              <div className="ml-4">
                <p className="text-sm font-medium text-slate-600">Inventory Value</p>
                <p className="text-2xl font-bold text-slate-900" data-testid="inventory-value">₹{stats.inventory_value.toLocaleString()}</p>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Alerts */}
      {alerts.length > 0 && (
        <Card data-testid="alerts-section">
          <CardHeader>
            <CardTitle className="flex items-center">
              <Bell className="w-5 h-5 mr-2" />
              Alerts ({alerts.length})
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {alerts.map((alert) => (
                <Alert key={alert.id} className="border-l-4 border-l-red-500">
                  <AlertTriangle className="h-4 w-4" />
                  <AlertDescription className="flex justify-between items-center">
                    <span>{alert.message}</span>
                    <div className="flex space-x-2">
                      <Button size="sm" onClick={() => handleReorder(alert.entity_id)} data-testid={`reorder-${alert.entity_id}`}>
                        Generate PO
                      </Button>
                    </div>
                  </AlertDescription>
                </Alert>
              ))}
            </div>
          </CardContent>
        </Card>
      )}

      {/* Products Table */}
      <Card>
        <CardHeader>
          <div className="flex justify-between items-center">
            <CardTitle>Products Inventory</CardTitle>
            <Button onClick={() => setShowAddProduct(true)} data-testid="add-product-button">
              <Plus className="w-4 h-4 mr-2" />
              Add Product
            </Button>
          </div>
        </CardHeader>
        <CardContent>
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>SKU</TableHead>
                <TableHead>Name</TableHead>
                <TableHead>Category</TableHead>
                <TableHead>Quantity</TableHead>
                <TableHead>Status</TableHead>
                <TableHead>Unit Price</TableHead>
                <TableHead>Actions</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {products.map((product) => {
                const status = getStockStatus(product.quantity, product.reorder_point);
                return (
                  <TableRow key={product.id} data-testid={`product-row-${product.id}`}>
                    <TableCell className="font-medium">{product.sku}</TableCell>
                    <TableCell>{product.name}</TableCell>
                    <TableCell>{product.category}</TableCell>
                    <TableCell>{product.quantity}</TableCell>
                    <TableCell>
                      <Badge className={status.color}>{status.label}</Badge>
                    </TableCell>
                    <TableCell>₹{product.unit_price}</TableCell>
                    <TableCell>
                      <div className="flex space-x-2">
                        <Button 
                          size="sm" 
                          variant="outline"
                          onClick={() => setEditingProduct(product)}
                          data-testid={`edit-product-${product.id}`}
                        >
                          <Edit className="w-3 h-3" />
                        </Button>
                        <Button 
                          size="sm" 
                          variant="outline"
                          onClick={() => handleDeleteProduct(product.id)}
                          data-testid={`delete-product-${product.id}`}
                        >
                          <Trash2 className="w-3 h-3" />
                        </Button>
                      </div>
                    </TableCell>
                  </TableRow>
                );
              })}
            </TableBody>
          </Table>
        </CardContent>
      </Card>

      {/* Add Product Dialog */}
      <Dialog open={showAddProduct} onOpenChange={setShowAddProduct}>
        <DialogContent data-testid="add-product-dialog">
          <DialogHeader>
            <DialogTitle>Add New Product</DialogTitle>
            <DialogDescription>
              Enter the product details below to add it to your inventory.
            </DialogDescription>
          </DialogHeader>
          
          <form onSubmit={handleAddProduct} className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <div className="space-y-2">
                <Label htmlFor="sku">SKU</Label>
                <Input
                  id="sku"
                  placeholder="e.g., PROD001"
                  value={newProduct.sku}
                  onChange={(e) => setNewProduct(prev => ({...prev, sku: e.target.value}))}
                  required
                />
              </div>
              <div className="space-y-2">
                <Label htmlFor="name">Product Name</Label>
                <Input
                  id="name"
                  placeholder="Product name"
                  value={newProduct.name}
                  onChange={(e) => setNewProduct(prev => ({...prev, name: e.target.value}))}
                  required
                />
              </div>
            </div>
            
            <div className="grid grid-cols-2 gap-4">
              <div className="space-y-2">
                <Label htmlFor="category">Category</Label>
                <Input
                  id="category"
                  placeholder="e.g., Electronics"
                  value={newProduct.category}
                  onChange={(e) => setNewProduct(prev => ({...prev, category: e.target.value}))}
                  required
                />
              </div>
              <div className="space-y-2">
                <Label htmlFor="quantity">Initial Quantity</Label>
                <Input
                  id="quantity"
                  type="number"
                  min="0"
                  value={newProduct.quantity}
                  onChange={(e) => setNewProduct(prev => ({...prev, quantity: parseInt(e.target.value)}))}
                  required
                />
              </div>
            </div>
            
            <div className="grid grid-cols-2 gap-4">
              <div className="space-y-2">
                <Label htmlFor="reorder_point">Reorder Point</Label>
                <Input
                  id="reorder_point"
                  type="number"
                  min="0"
                  value={newProduct.reorder_point}
                  onChange={(e) => setNewProduct(prev => ({...prev, reorder_point: parseInt(e.target.value)}))}
                  required
                />
              </div>
              <div className="space-y-2">
                <Label htmlFor="unit_price">Unit Price (₹)</Label>
                <Input
                  id="unit_price"
                  type="number"
                  step="0.01"
                  min="0"
                  value={newProduct.unit_price}
                  onChange={(e) => setNewProduct(prev => ({...prev, unit_price: parseFloat(e.target.value)}))}
                  required
                />
              </div>
            </div>
            
            <div className="flex justify-end space-x-2">
              <Button type="button" variant="outline" onClick={() => setShowAddProduct(false)}>
                Cancel
              </Button>
              <Button type="submit" data-testid="save-product-button">
                Add Product
              </Button>
            </div>
          </form>
        </DialogContent>
      </Dialog>
    </div>
  );
};

// Analytics Component
const AnalyticsPage = () => {
  const [uploads, setUploads] = useState([]);
  const [currentAnalysis, setCurrentAnalysis] = useState(null);
  const [loading, setLoading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);

  const handleFileUpload = async (event) => {
    const file = event.target.files[0];
    if (!file) return;

    const formData = new FormData();
    formData.append('file', file);

    setLoading(true);
    setUploadProgress(0);

    try {
      const response = await axios.post(`${API}/analytics/upload`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
        onUploadProgress: (progressEvent) => {
          const progress = Math.round((progressEvent.loaded * 100) / progressEvent.total);
          setUploadProgress(progress);
        }
      });

      toast.success('File uploaded successfully');
      
      // Generate insights
      const insightsResponse = await axios.post(`${API}/analytics/insights`, {
        upload_id: response.data.upload_id
      });

      setCurrentAnalysis(insightsResponse.data);
      
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Upload failed');
    } finally {
      setLoading(false);
      setUploadProgress(0);
    }
  };

  return (
    <div className="space-y-6" data-testid="analytics-page">
      <Card>
        <CardHeader>
          <CardTitle>Schema-Free Analytics</CardTitle>
          <CardDescription>
            Upload any CSV or Excel file for AI-powered insights using our offline LLM
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="border-2 border-dashed border-slate-300 rounded-lg p-8 text-center">
            <input
              type="file"
              accept=".csv,.xlsx,.xls"
              onChange={handleFileUpload}
              className="hidden"
              id="file-upload"
              data-testid="file-upload-input"
            />
            <label
              htmlFor="file-upload"
              className="cursor-pointer flex flex-col items-center space-y-4"
            >
              <Upload className="h-12 w-12 text-slate-400" />
              <div>
                <p className="text-lg font-medium text-slate-600">
                  Drop your CSV/Excel file here or click to browse
                </p>
                <p className="text-sm text-slate-500">
                  Supports CSV, XLSX, and XLS files up to 50MB
                </p>
              </div>
            </label>
          </div>
          
          {loading && (
            <div className="mt-4">
              <Progress value={uploadProgress} className="w-full" />
              <p className="text-sm text-slate-600 mt-2">
                {uploadProgress < 100 ? 'Uploading...' : 'Analyzing with AI...'}
              </p>
            </div>
          )}
        </CardContent>
      </Card>

      {currentAnalysis && (
        <Card data-testid="analysis-results">
          <CardHeader>
            <CardTitle>Analysis Results</CardTitle>
            <CardDescription>AI-generated insights from your data</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-6">
              {/* Dataset Overview */}
              <div>
                <h3 className="font-semibold mb-2">Dataset Overview</h3>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                  <div className="bg-blue-50 p-3 rounded-lg">
                    <p className="text-sm text-blue-600">Rows</p>
                    <p className="text-xl font-bold text-blue-800">{currentAnalysis.analysis.shape.rows}</p>
                  </div>
                  <div className="bg-green-50 p-3 rounded-lg">
                    <p className="text-sm text-green-600">Columns</p>
                    <p className="text-xl font-bold text-green-800">{currentAnalysis.analysis.shape.columns}</p>
                  </div>
                  <div className="bg-yellow-50 p-3 rounded-lg">
                    <p className="text-sm text-yellow-600">Missing Values</p>
                    <p className="text-xl font-bold text-yellow-800">
                      {Object.values(currentAnalysis.analysis.missing_values).reduce((a, b) => a + b, 0)}
                    </p>
                  </div>
                  <div className="bg-purple-50 p-3 rounded-lg">
                    <p className="text-sm text-purple-600">Numeric Columns</p>
                    <p className="text-xl font-bold text-purple-800">
                      {Object.keys(currentAnalysis.analysis.numeric_summary).length}
                    </p>
                  </div>
                </div>
              </div>

              {/* AI Insights */}
              <div>
                <h3 className="font-semibold mb-2">AI Insights</h3>
                <div className="bg-slate-50 p-4 rounded-lg">
                  <pre className="whitespace-pre-wrap text-sm text-slate-700">
                    {currentAnalysis.insights}
                  </pre>
                </div>
              </div>

              {/* Suggested Charts */}
              {currentAnalysis.charts_suggestions && currentAnalysis.charts_suggestions.length > 0 && (
                <div>
                  <h3 className="font-semibold mb-2">Recommended Visualizations</h3>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    {currentAnalysis.charts_suggestions.map((chart, index) => (
                      <div key={index} className="border rounded-lg p-4">
                        <div className="flex items-center space-x-2">
                          <BarChart3 className="w-5 h-5 text-blue-600" />
                          <div>
                            <p className="font-medium">{chart.type.replace('_', ' ').toUpperCase()}</p>
                            <p className="text-sm text-slate-600">Column: {chart.column}</p>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
};

// Suppliers Component
const SuppliersPage = () => {
  const [suppliers, setSuppliers] = useState([]);
  const [recommendations, setRecommendations] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showAddSupplier, setShowAddSupplier] = useState(false);
  const [coordinates, setCoordinates] = useState({ lat: 19.0760, lon: 72.8777 }); // Default Mumbai
  const [filters, setFilters] = useState({ category: '', w_rating: 0.7, w_distance: 0.3 });

  const fetchSuppliers = async () => {
    try {
      const response = await axios.get(`${API}/suppliers`);
      setSuppliers(response.data);
    } catch (error) {
      toast.error('Failed to fetch suppliers');
    } finally {
      setLoading(false);
    }
  };

  const fetchRecommendations = async () => {
    try {
      const params = {
        vendor_lat: coordinates.lat,
        vendor_lon: coordinates.lon,
        category: filters.category || undefined,
        w_rating: filters.w_rating,
        w_distance: filters.w_distance,
        limit: 10
      };

      const response = await axios.get(`${API}/recommendations`, { params });
      setRecommendations(response.data);
    } catch (error) {
      toast.error('Failed to fetch recommendations');
    }
  };

  useEffect(() => {
    fetchSuppliers();
  }, []);

  useEffect(() => {
    if (suppliers.length > 0) {
      fetchRecommendations();
    }
  }, [suppliers, coordinates, filters]);

  const seedSupplierData = async () => {
    try {
      await axios.get(`${API}/seed/sample-data`);
      toast.success('Sample data seeded successfully');
      fetchSuppliers();
    } catch (error) {
      toast.error('Failed to seed sample data');
    }
  };

  return (
    <div className="space-y-6" data-testid="suppliers-page">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-2xl font-bold text-slate-800">Supplier Management</h1>
          <p className="text-slate-600">Manage suppliers and get AI-powered recommendations</p>
        </div>
        <div className="flex space-x-2">
          <Button onClick={seedSupplierData} variant="outline" data-testid="seed-suppliers-button">
            <Upload className="w-4 h-4 mr-2" />
            Seed Sample Data
          </Button>
          <Button onClick={() => setShowAddSupplier(true)} data-testid="add-supplier-button">
            <Plus className="w-4 h-4 mr-2" />
            Add Supplier
          </Button>
        </div>
      </div>

      {/* Recommendation Filters */}
      <Card>
        <CardHeader>
          <CardTitle>Recommendation Settings</CardTitle>
          <CardDescription>
            Configure your location and preferences for supplier recommendations
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <div className="space-y-2">
              <Label htmlFor="latitude">Latitude</Label>
              <Input
                id="latitude"
                type="number"
                step="0.0001"
                value={coordinates.lat}
                onChange={(e) => setCoordinates(prev => ({...prev, lat: parseFloat(e.target.value)}))}
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="longitude">Longitude</Label>
              <Input
                id="longitude"
                type="number"
                step="0.0001"
                value={coordinates.lon}
                onChange={(e) => setCoordinates(prev => ({...prev, lon: parseFloat(e.target.value)}))}
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="rating-weight">Rating Weight</Label>
              <Input
                id="rating-weight"
                type="number"
                step="0.1"
                min="0"
                max="1"
                value={filters.w_rating}
                onChange={(e) => setFilters(prev => ({...prev, w_rating: parseFloat(e.target.value)}))}
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="distance-weight">Distance Weight</Label>
              <Input
                id="distance-weight"
                type="number"
                step="0.1"
                min="0"
                max="1"
                value={filters.w_distance}
                onChange={(e) => setFilters(prev => ({...prev, w_distance: parseFloat(e.target.value)}))}
              />
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Recommendations */}
      <Card data-testid="supplier-recommendations">
        <CardHeader>
          <CardTitle>Supplier Recommendations</CardTitle>
          <CardDescription>
            Based on distance, rating, and your preferences
          </CardDescription>
        </CardHeader>
        <CardContent>
          {recommendations.length === 0 ? (
            <div className="text-center py-8 text-slate-500">
              No recommendations available. Try seeding sample data first.
            </div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {recommendations.map((supplier) => (
                <div key={supplier.id} className="border rounded-lg p-4 hover:shadow-md transition-shadow">
                  <div className="flex justify-between items-start mb-2">
                    <h3 className="font-semibold text-lg">{supplier.name}</h3>
                    <Badge variant="outline" className="ml-2">
                      Score: {supplier.score}
                    </Badge>
                  </div>
                  
                  <div className="space-y-2 text-sm text-slate-600">
                    <div className="flex items-center">
                      <MapPin className="w-4 h-4 mr-1" />
                      {supplier.city} ({supplier.distance_km}km)
                    </div>
                    <div className="flex items-center">
                      <Star className="w-4 h-4 mr-1 fill-yellow-400 text-yellow-400" />
                      {supplier.rating}/5.0
                    </div>
                    <div className="flex items-center">
                      <Package className="w-4 h-4 mr-1" />
                      {supplier.product_categories}
                    </div>
                    <div className="flex items-center">
                      <Clock className="w-4 h-4 mr-1" />
                      {supplier.delivery_time_days} days delivery
                    </div>
                    {supplier.contact_info && (
                      <div className="text-xs">
                        Contact: {supplier.contact_info}
                      </div>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
};

// Purchase Orders Component  
const PurchaseOrdersPage = () => {
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);

  const fetchOrders = async () => {
    try {
      const response = await axios.get(`${API}/purchase_orders`);
      setOrders(response.data);
    } catch (error) {
      toast.error('Failed to fetch purchase orders');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchOrders();
  }, []);

  const handleApprove = async (orderId) => {
    try {
      await axios.put(`${API}/purchase_orders/${orderId}/approve`);
      toast.success('Purchase order approved');
      fetchOrders();
    } catch (error) {
      toast.error('Failed to approve order');
    }
  };

  const handleReceive = async (orderId) => {
    try {
      await axios.put(`${API}/purchase_orders/${orderId}/receive`);
      toast.success('Order received and inventory updated');
      fetchOrders();
    } catch (error) {
      toast.error('Failed to receive order');
    }
  };

  return (
    <div className="space-y-6" data-testid="purchase-orders-page">
      <Card>
        <CardHeader>
          <CardTitle>Purchase Orders</CardTitle>
          <CardDescription>Manage your purchase orders and track deliveries</CardDescription>
        </CardHeader>
        <CardContent>
          {loading ? (
            <div className="flex items-center justify-center h-32">
              <RefreshCw className="w-6 h-6 animate-spin" />
            </div>
          ) : orders.length === 0 ? (
            <div className="text-center py-8 text-slate-500">
              No purchase orders found. Create reorder suggestions from the inventory page.
            </div>
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Order ID</TableHead>
                  <TableHead>Product</TableHead>
                  <TableHead>Quantity</TableHead>
                  <TableHead>Total Price</TableHead>
                  <TableHead>Status</TableHead>
                  <TableHead>Created</TableHead>
                  <TableHead>Actions</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {orders.map((order) => (
                  <TableRow key={order.id} data-testid={`order-row-${order.id}`}>
                    <TableCell>#{order.id}</TableCell>
                    <TableCell>Product ID: {order.product_id}</TableCell>
                    <TableCell>{order.quantity}</TableCell>
                    <TableCell>₹{order.total_price.toLocaleString()}</TableCell>
                    <TableCell>
                      <Badge 
                        className={
                          order.status === 'pending' ? 'bg-yellow-100 text-yellow-800' :
                          order.status === 'approved' ? 'bg-blue-100 text-blue-800' :
                          order.status === 'received' ? 'bg-green-100 text-green-800' :
                          'bg-gray-100 text-gray-800'
                        }
                      >
                        {order.status}
                      </Badge>
                    </TableCell>
                    <TableCell>{new Date(order.created_at).toLocaleDateString()}</TableCell>
                    <TableCell>
                      <div className="flex space-x-2">
                        {order.status === 'pending' && (
                          <Button 
                            size="sm" 
                            onClick={() => handleApprove(order.id)}
                            data-testid={`approve-order-${order.id}`}
                          >
                            Approve
                          </Button>
                        )}
                        {order.status === 'approved' && (
                          <Button 
                            size="sm" 
                            onClick={() => handleReceive(order.id)}
                            data-testid={`receive-order-${order.id}`}
                          >
                            Receive
                          </Button>
                        )}
                      </div>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>
    </div>
  );
};

// Protected Route Component
const ProtectedRoute = ({ children }) => {
  const { user, loading } = React.useContext(AuthContext);
  
  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <RefreshCw className="w-8 h-8 animate-spin" />
      </div>
    );
  }
  
  return user ? children : <Navigate to="/login" replace />;
};

// Utility function to seed sample data
const seedSampleData = async () => {
  try {
    await axios.get(`${API}/seed/sample-data`);
    toast.success('Sample data seeded successfully! Check all modules.');
    window.location.reload(); // Refresh to see new data
  } catch (error) {
    toast.error('Failed to seed sample data');
  }
};

// Main App Component
function App() {
  return (
    <div className="App">
      <AuthProvider>
        <Router>
          <Routes>
            <Route path="/login" element={<LoginPage />} />
            <Route path="/" element={<Navigate to="/dashboard" replace />} />
            <Route 
              path="/dashboard" 
              element={
                <ProtectedRoute>
                  <DashboardLayout>
                    <InventoryDashboard />
                  </DashboardLayout>
                </ProtectedRoute>
              } 
            />
            <Route 
              path="/analytics" 
              element={
                <ProtectedRoute>
                  <DashboardLayout>
                    <AnalyticsPage />
                  </DashboardLayout>
                </ProtectedRoute>
              } 
            />
            <Route 
              path="/suppliers" 
              element={
                <ProtectedRoute>
                  <DashboardLayout>
                    <SuppliersPage />
                  </DashboardLayout>
                </ProtectedRoute>
              } 
            />
            <Route 
              path="/orders" 
              element={
                <ProtectedRoute>
                  <DashboardLayout>
                    <PurchaseOrdersPage />
                  </DashboardLayout>
                </ProtectedRoute>
              } 
            />
          </Routes>
        </Router>
        <Toaster position="top-right" />
      </AuthProvider>
    </div>
  );
}

export default App;
import React, { useState, useEffect } from "react";
import { Layout, Menu, Card, Row, Col, Typography, Avatar, Badge, List, Input, Button, Upload, message, Space, Tooltip } from "antd";
import { DashboardOutlined, UserOutlined, RobotOutlined, CodeOutlined, UploadOutlined } from "@ant-design/icons";
import logo from "./assets/jgnext-logo.png"; // Coloque sua logo em src/assets/

const { Header, Sider, Content } = Layout;
const { Title, Text } = Typography;

// SVGs dos pinguins (cada um com um acessório diferente)
const PenguinAnalise = () => (
  <svg width="48" height="48" viewBox="0 0 48 48">
    <ellipse cx="24" cy="32" rx="14" ry="16" fill="#222" />
    <ellipse cx="24" cy="36" rx="10" ry="12" fill="#fff" />
    <ellipse cx="19" cy="28" rx="2" ry="2.5" fill="#fff" />
    <ellipse cx="29" cy="28" rx="2" ry="2.5" fill="#fff" />
    <ellipse cx="19" cy="28" rx="1" ry="1.2" fill="#222" />
    <ellipse cx="29" cy="28" rx="1" ry="1.2" fill="#222" />
    <polygon points="23,32 25,32 24,34" fill="#ffb300" />
    <rect x="21" y="38" width="6" height="2" fill="#1976d2" />
    <polygon points="21,39 19,40 21,41" fill="#1976d2" />
    <polygon points="27,39 29,40 27,41" fill="#1976d2" />
    <circle cx="32" cy="26" r="3" stroke="#1976d2" strokeWidth="1.5" fill="none" />
    <rect x="34" y="28" width="1" height="4" fill="#1976d2" transform="rotate(30 34 28)" />
  </svg>
);

const PenguinAutomacao = () => (
  <svg width="48" height="48" viewBox="0 0 48 48">
    <ellipse cx="24" cy="32" rx="14" ry="16" fill="#222" />
    <ellipse cx="24" cy="36" rx="10" ry="12" fill="#fff" />
    <ellipse cx="19" cy="28" rx="2" ry="2.5" fill="#fff" />
    <ellipse cx="29" cy="28" rx="2" ry="2.5" fill="#fff" />
    <ellipse cx="19" cy="28" rx="1" ry="1.2" fill="#222" />
    <ellipse cx="29" cy="28" rx="1" ry="1.2" fill="#222" />
    <polygon points="23,32 25,32 24,34" fill="#ffb300" />
    <ellipse cx="24" cy="22" rx="8" ry="4" fill="#ff9800" />
    <rect x="16" y="22" width="16" height="3" fill="#ffb300" />
  </svg>
);

const PenguinMarketing = () => (
  <svg width="48" height="48" viewBox="0 0 48 48">
    <ellipse cx="24" cy="32" rx="14" ry="16" fill="#222" />
    <ellipse cx="24" cy="36" rx="10" ry="12" fill="#fff" />
    <ellipse cx="19" cy="28" rx="2" ry="2.5" fill="#fff" />
    <ellipse cx="29" cy="28" rx="2" ry="2.5" fill="#fff" />
    <ellipse cx="19" cy="28" rx="1" ry="1.2" fill="#222" />
    <ellipse cx="29" cy="28" rx="1" ry="1.2" fill="#222" />
    <polygon points="23,32 25,32 24,34" fill="#ffb300" />
    <polygon points="34,30 38,28 38,32" fill="#e91e63" />
    <rect x="33" y="29" width="2" height="4" fill="#e91e63" />
  </svg>
);

const PenguinFinanceiro = () => (
  <svg width="48" height="48" viewBox="0 0 48 48">
    <ellipse cx="24" cy="32" rx="14" ry="16" fill="#222" />
    <ellipse cx="24" cy="36" rx="10" ry="12" fill="#fff" />
    <ellipse cx="19" cy="28" rx="2" ry="2.5" fill="#fff" />
    <ellipse cx="29" cy="28" rx="2" ry="2.5" fill="#fff" />
    <ellipse cx="19" cy="28" rx="1" ry="1.2" fill="#222" />
    <ellipse cx="29" cy="28" rx="1" ry="1.2" fill="#222" />
    <polygon points="23,32 25,32 24,34" fill="#ffb300" />
    <rect x="22" y="38" width="4" height="6" fill="#388e3c" />
    <ellipse cx="36" cy="36" rx="3" ry="4" fill="#cddc39" />
    <text x="34" y="38" fontSize="10" fill="#388e3c">$</text>
  </svg>
);

const PenguinSuporte = () => (
  <svg width="48" height="48" viewBox="0 0 48 48">
    <ellipse cx="24" cy="32" rx="14" ry="16" fill="#222" />
    <ellipse cx="24" cy="36" rx="10" ry="12" fill="#fff" />
    <ellipse cx="19" cy="28" rx="2" ry="2.5" fill="#fff" />
    <ellipse cx="29" cy="28" rx="2" ry="2.5" fill="#fff" />
    <ellipse cx="19" cy="28" rx="1" ry="1.2" fill="#222" />
    <ellipse cx="29" cy="28" rx="1" ry="1.2" fill="#222" />
    <polygon points="23,32 25,32 24,34" fill="#ffb300" />
    <ellipse cx="24" cy="22" rx="8" ry="4" fill="#90caf9" />
    <rect x="16" y="22" width="16" height="2" fill="#1976d2" />
    <rect x="20" y="18" width="8" height="2" fill="#1976d2" />
  </svg>
);

const PenguinIntegracao = () => (
  <svg width="48" height="48" viewBox="0 0 48 48">
    <ellipse cx="24" cy="32" rx="14" ry="16" fill="#222" />
    <ellipse cx="24" cy="36" rx="10" ry="12" fill="#fff" />
    <ellipse cx="19" cy="28" rx="2" ry="2.5" fill="#fff" />
    <ellipse cx="29" cy="28" rx="2" ry="2.5" fill="#fff" />
    <ellipse cx="19" cy="28" rx="1" ry="1.2" fill="#222" />
    <ellipse cx="29" cy="28" rx="1" ry="1.2" fill="#222" />
    <polygon points="23,32 25,32 24,34" fill="#ffb300" />
    <rect x="34" y="34" width="6" height="2" fill="#00bcd4" />
    <rect x="36" y="32" width="2" height="6" fill="#00bcd4" />
  </svg>
);

const iaAgents = [
  { name: "Análise", icon: <PenguinAnalise /> },
  { name: "Automação", icon: <PenguinAutomacao /> },
  { name: "Marketing", icon: <PenguinMarketing /> },
  { name: "Financeiro", icon: <PenguinFinanceiro /> },
  { name: "Suporte", icon: <PenguinSuporte /> },
  { name: "Integração", icon: <PenguinIntegracao /> },
];

export default function AdminDashboard() {
  const [consoleInput, setConsoleInput] = useState("");
  const [consoleOutput, setConsoleOutput] = useState([
    "Bem-vindo ao painel JGNEXT!",
    "Digite comandos ou envie arquivos para as IAs."
  ]);
  const [iaActivity, setIaActivity] = useState([]);
  const [fileList, setFileList] = useState([]);

  useEffect(() => {
    const interval = setInterval(() => {
      setIaActivity([
        { time: "10:01", agent: "Análise", action: "Processando relatório", status: "processing" },
        { time: "10:02", agent: "Automação", action: "Executando rotina", status: "success" },
      ]);
    }, 3000);
    return () => clearInterval(interval);
  }, []);

  const handleConsoleCommand = () => {
    if (!consoleInput) return;
    setConsoleOutput([...consoleOutput, `> ${consoleInput}`, "Resposta da IA: ..."]);
    setConsoleInput("");
  };

  const uploadProps = {
    name: "file",
    multiple: false,
    action: "/api/ia/upload",
    onChange(info) {
      let fileList = [...info.fileList];
      setFileList(fileList);
      if (info.file.status === "done") {
        message.success(`${info.file.name} enviado com sucesso`);
        setConsoleOutput([...consoleOutput, `Arquivo enviado: ${info.file.name}`]);
      } else if (info.file.status === "error") {
        message.error(`${info.file.name} falhou ao enviar`);
      }
    },
    showUploadList: false,
  };

  return (
    <Layout style={{ minHeight: "100vh" }}>
      <Sider theme="dark" collapsible>
        <div style={{ margin: 16, textAlign: "center" }}>
          <Avatar src={logo} size={64} shape="square" />
          <Title level={4} style={{ color: "#fff", marginTop: 8 }}>JGNEXT Admin</Title>
        </div>
        <Menu theme="dark" defaultSelectedKeys={["dashboard"]} mode="inline">
          <Menu.Item key="dashboard" icon={<DashboardOutlined />}>Dashboard</Menu.Item>
          <Menu.Item key="clients" icon={<UserOutlined />}>Clientes</Menu.Item>
          <Menu.Item key="ia" icon={<RobotOutlined />}>Monitor IA</Menu.Item>
          <Menu.Item key="console" icon={<CodeOutlined />}>Console</Menu.Item>
        </Menu>
      </Sider>
      <Layout>
        <Header style={{ background: "#fff", padding: 0, boxShadow: "0 2px 8px #f0f1f2" }}>
          <Row align="middle" justify="space-between" style={{ padding: "0 24px" }}>
            <Col>
              <Title level={3} style={{ margin: 0 }}>Painel Administrativo</Title>
            </Col>
            <Col>
              <Badge status="processing" text="IA Online" />
            </Col>
          </Row>
        </Header>
        <Content style={{ margin: "24px 16px 0" }}>
          <Row gutter={24}>
            <Col xs={24} md={16}>
              <Card bordered={false} style={{ marginBottom: 24 }}>
                <Row gutter={16} justify="center" align="middle">
                  {iaAgents.map(agent => (
                    <Col key={agent.name} span={4} style={{ textAlign: "center" }}>
                      <Tooltip title={agent.name}>
                        <div>{agent.icon}</div>
                        <Text>{agent.name}</Text>
                      </Tooltip>
                    </Col>
                  ))}
                </Row>
              </Card>
              <Card title="Console de Comando e Upload" bordered={false}>
                <div style={{ background: "#111", color: "#0f0", minHeight: 180, padding: 12, fontFamily: "monospace", borderRadius: 4, marginBottom: 8, maxHeight: 220, overflowY: "auto" }}>
                  {consoleOutput.map((line, idx) => <div key={idx}>{line}</div>)}
                </div>
                <Space>
                  <Input
                    style={{ width: 300 }}
                    value={consoleInput}
                    onChange={e => setConsoleInput(e.target.value)}
                    onPressEnter={handleConsoleCommand}
                    placeholder="Digite um comando para a IA"
                  />
                  <Button type="primary" icon={<CodeOutlined />} onClick={handleConsoleCommand}>Enviar</Button>
                  <Upload {...uploadProps}>
                    <Button icon={<UploadOutlined />}>Upload</Button>
                  </Upload>
                </Space>
              </Card>
            </Col>
            <Col xs={24} md={8}>
              <Card title="Atividade das IAs (Tempo Real)" bordered={false} style={{ height: "100%" }}>
                <List
                  itemLayout="horizontal"
                  dataSource={iaActivity}
                  renderItem={item => (
                    <List.Item>
                      <List.Item.Meta
                        avatar={<RobotOutlined style={{ color: "#1890ff" }} />}
                        title={<Text>{item.agent}: {item.action}</Text>}
                        description={<Text type="secondary">{item.time}</Text>}
                      />
                      <Badge status={item.status === "processing" ? "processing" : "success"} />
                    </List.Item>
                  )}
                />
              </Card>
            </Col>
          </Row>
        </Content>
      </Layout>
    </Layout>
  );
}
